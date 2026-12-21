package com.minefade.nativeengine;

/**
 * Decodes Android native tombstones without coupling binary protobuf parsing
 * to the Activity lifecycle. Kept independent so startup and UI code stay small.
 */
public final class NativeCrashTrace {
    private NativeCrashTrace() {}

        private static final class TombstoneProtoReader {
            private final byte[] data;
            private final int limit;
            private int position;
    
            TombstoneProtoReader(byte[] data) {
                this(data, 0, data.length);
            }
    
            private TombstoneProtoReader(byte[] data, int start, int end) {
                this.data = data;
                this.position = start;
                this.limit = end;
            }
    
            boolean hasRemaining() { return position < limit; }
    
            int readTag() {
                if (!hasRemaining()) return 0;
                long tag = readVarint();
                if (tag == 0L || tag > Integer.MAX_VALUE) {
                    throw new IllegalArgumentException("Invalid tombstone protobuf tag");
                }
                return (int) tag;
            }
    
            long readVarint() {
                long value = 0L;
                for (int shift = 0; shift < 64; shift += 7) {
                    if (position >= limit) throw new IllegalArgumentException("Truncated protobuf varint");
                    int next = data[position++] & 0xff;
                    value |= ((long) (next & 0x7f)) << shift;
                    if ((next & 0x80) == 0) return value;
                }
                throw new IllegalArgumentException("Oversized protobuf varint");
            }
    
            private int readLength() {
                long length = readVarint();
                if (length < 0L || length > (long) (limit - position)) {
                    throw new IllegalArgumentException("Invalid protobuf field length");
                }
                return (int) length;
            }
    
            String readString() {
                int length = readLength();
                String value = new String(data, position, length,
                        java.nio.charset.StandardCharsets.UTF_8);
                position += length;
                return value;
            }
    
            TombstoneProtoReader readMessage() {
                int length = readLength();
                int start = position;
                position += length;
                return new TombstoneProtoReader(data, start, start + length);
            }
    
            void skipField(int tag) {
                final int wireType = tag & 7;
                final int fieldNumber = tag >>> 3;
                switch (wireType) {
                    case 0: readVarint(); return;
                    case 1:
                        if (limit - position < 8) throw new IllegalArgumentException("Truncated fixed64");
                        position += 8; return;
                    case 2:
                        int length = readLength();
                        position += length; return;
                    case 3:
                        // Tolerate deprecated protobuf groups used by OEM extensions.
                        while (hasRemaining()) {
                            int nestedTag = readTag();
                            if ((nestedTag & 7) == 4) {
                                if ((nestedTag >>> 3) != fieldNumber) {
                                    throw new IllegalArgumentException("Mismatched protobuf end-group");
                                }
                                return;
                            }
                            skipField(nestedTag);
                        }
                        throw new IllegalArgumentException("Unterminated protobuf group");
                    case 4: return;
                    case 5:
                        if (limit - position < 4) throw new IllegalArgumentException("Truncated fixed32");
                        position += 4; return;
                    default: throw new IllegalArgumentException("Unsupported protobuf wire type");
                }
            }
        }
    
        private static String parseTombstoneSignal(TombstoneProtoReader reader) {
            int number = 0;
            int code = 0;
            String name = "";
            String codeName = "";
            boolean hasFaultAddress = false;
            long faultAddress = 0L;
            while (reader.hasRemaining()) {
                int tag = reader.readTag();
                int field = tag >>> 3;
                int wire = tag & 7;
                if (field == 1 && wire == 0) number = (int) reader.readVarint();
                else if (field == 2 && wire == 2) name = reader.readString();
                else if (field == 3 && wire == 0) code = (int) reader.readVarint();
                else if (field == 4 && wire == 2) codeName = reader.readString();
                else if (field == 8 && wire == 0) hasFaultAddress = reader.readVarint() != 0L;
                else if (field == 9 && wire == 0) faultAddress = reader.readVarint();
                else reader.skipField(tag);
            }
            if (name.isEmpty()) name = "señal " + number;
            return name + " (" + number + "), código " + code
                    + (codeName.isEmpty() ? "" : " / " + codeName)
                    + (hasFaultAddress ? ", dirección de fallo 0x" + Long.toHexString(faultAddress) : "");
        }
    
        private static String parseTombstoneFrame(TombstoneProtoReader reader, int index) {
            String function = "";
            String file = "";
            long pc = 0L;
            long sp = 0L;
            long relativePc = 0L;
            long offset = 0L;
            String buildId = "";
            while (reader.hasRemaining()) {
                int tag = reader.readTag();
                int field = tag >>> 3;
                int wire = tag & 7;
                if (field == 1 && wire == 0) relativePc = reader.readVarint();
                else if (field == 2 && wire == 0) pc = reader.readVarint();
                else if (field == 3 && wire == 0) sp = reader.readVarint();
                else if (field == 4 && wire == 2) function = reader.readString();
                else if (field == 5 && wire == 0) offset = reader.readVarint();
                else if (field == 6 && wire == 2) file = reader.readString();
                else if (field == 8 && wire == 2) buildId = reader.readString();
                else reader.skipField(tag);
            }
            if (function.isEmpty() && file.isEmpty()) return "";
            StringBuilder frame = new StringBuilder();
            frame.append("  #").append(index).append(' ');
            frame.append(function.isEmpty() ? file : function);
            if (offset != 0L) frame.append("+0x").append(Long.toHexString(offset));
            if (!file.isEmpty() && !file.equals(function)) frame.append(" (").append(file).append(')');
            if (pc != 0L) frame.append(" [pc=0x").append(Long.toHexString(pc)).append(']');
            if (sp != 0L) frame.append(" [sp=0x").append(Long.toHexString(sp)).append(']');
            if (relativePc != 0L) frame.append(" [rel_pc=0x").append(Long.toHexString(relativePc)).append(']');
            if (!buildId.isEmpty()) frame.append(" [build-id=").append(buildId).append(']');
            return frame.toString();
        }
    
        private static String parseTombstoneRegister(TombstoneProtoReader reader) {
            String name = "";
            long value = 0L;
            while (reader.hasRemaining()) {
                int tag = reader.readTag();
                int field = tag >>> 3;
                int wire = tag & 7;
                if (field == 1 && wire == 2) name = reader.readString();
                else if (field == 2 && wire == 0) value = reader.readVarint();
                else reader.skipField(tag);
            }
            return name.isEmpty() ? "" : "  " + name + "=0x" + Long.toHexString(value) + "\n";
        }
    
        private static String parseTombstoneThread(TombstoneProtoReader reader, boolean signalThread) {
            int tid = 0;
            String name = "";
            java.util.ArrayList<String> registers = new java.util.ArrayList<>();
            java.util.ArrayList<String> frames = new java.util.ArrayList<>();
            java.util.ArrayList<String> notes = new java.util.ArrayList<>();
            while (reader.hasRemaining()) {
                int tag = reader.readTag();
                int field = tag >>> 3;
                int wire = tag & 7;
                if (field == 1 && wire == 0) tid = (int) reader.readVarint();
                else if (field == 2 && wire == 2) name = reader.readString();
                else if (field == 3 && wire == 2) {
                    String register = parseTombstoneRegister(reader.readMessage());
                    if (!register.isEmpty()) registers.add(register);
                } else if (field == 4 && wire == 2) {
                    String frame = parseTombstoneFrame(reader.readMessage(), frames.size());
                    if (!frame.isEmpty()) frames.add(frame);
                } else if (field == 7 && wire == 2) notes.add(reader.readString());
                else if (field == 9 && wire == 2) notes.add("ELF no legible: " + reader.readString());
                else reader.skipField(tag);
            }
            // Keep the crashing thread even when Android could not recover its registers
            // or unwind its stack. Without this, the report showed the crashing TID in
            // the header but silently omitted the only thread needed for symbolication.
            if (frames.isEmpty() && registers.isEmpty() && !signalThread) return "";
            StringBuilder result = new StringBuilder();
            result.append("Hilo ").append(tid);
            if (signalThread) result.append(" [HILO QUE RECIBIÓ LA SEÑAL]");
            if (!name.isEmpty()) result.append(" (").append(name).append(')');
            result.append(":\n");
            for (String register : registers) result.append(register);
            if (frames.isEmpty() && registers.isEmpty()) {
                result.append("  Nota: Android identificó este hilo como receptor de la señal, pero no incluyó registros ni marcos de pila.\n");
            }
            for (String note : notes) result.append("  Nota: ").append(note).append('\n');
            for (String frame : frames) result.append(frame).append('\n');
            return result.toString();
        }
    
        private static String parseTombstoneMapping(TombstoneProtoReader reader) {
            long begin = 0L;
            long end = 0L;
            long offset = 0L;
            String name = "";
            String buildId = "";
            while (reader.hasRemaining()) {
                int tag = reader.readTag();
                int field = tag >>> 3;
                int wire = tag & 7;
                if (field == 1 && wire == 0) begin = reader.readVarint();
                else if (field == 2 && wire == 0) end = reader.readVarint();
                else if (field == 3 && wire == 0) offset = reader.readVarint();
                else if (field == 7 && wire == 2) name = reader.readString();
                else if (field == 8 && wire == 2) buildId = reader.readString();
                else reader.skipField(tag);
            }
            if (name.isEmpty()) return "";
            if (!(name.contains("libminefade_native") || name.contains("libGLES")
                    || name.contains("libEGL") || name.contains("libvulkan")
                    || name.contains("libhwui") || name.contains("libutils")
                    || name.contains("libbinder") || name.contains("liblog")
                    || name.endsWith("/libc.so") || name.contains("libandroid_runtime")
                    || name.contains("/libart.so"))) return "";
            return "  " + name + " [0x" + Long.toHexString(begin) + "-0x"
                    + Long.toHexString(end) + ", offset=0x" + Long.toHexString(offset)
                    + (buildId.isEmpty() ? "" : ", build-id=" + buildId) + "]";
        }
    
        private static String parseTombstoneCause(TombstoneProtoReader reader) {
            String message = "";
            while (reader.hasRemaining()) {
                int tag = reader.readTag();
                int field = tag >>> 3;
                int wire = tag & 7;
                if (field == 1 && wire == 2) message = reader.readString();
                else reader.skipField(tag);
            }
            return message;
        }
    
        private static int parseTombstoneProto(TombstoneProtoReader reader, StringBuilder output) {
            int recognized = 0;
            int architecture = -1;
            long pid = 0L;
            long tid = 0L;
            String fingerprint = "";
            String timestamp = "";
            String abortMessage = "";
            String signal = "";
            java.util.ArrayList<String> commands = new java.util.ArrayList<>();
            java.util.ArrayList<String> causes = new java.util.ArrayList<>();
            java.util.ArrayList<String> threads = new java.util.ArrayList<>();
            java.util.ArrayList<String> mappings = new java.util.ArrayList<>();
            while (reader.hasRemaining()) {
                int tag = reader.readTag();
                int field = tag >>> 3;
                int wire = tag & 7;
                if (field == 1 && wire == 0) { architecture = (int) reader.readVarint(); recognized++; }
                else if (field == 2 && wire == 2) { fingerprint = reader.readString(); recognized++; }
                else if (field == 3 && wire == 2) { reader.readString(); recognized++; }
                else if (field == 4 && wire == 2) { timestamp = reader.readString(); recognized++; }
                else if (field == 5 && wire == 0) { pid = reader.readVarint(); recognized++; }
                else if (field == 6 && wire == 0) { tid = reader.readVarint(); recognized++; }
                else if (field == 9 && wire == 2) { commands.add(reader.readString()); recognized++; }
                else if (field == 10 && wire == 2) { signal = parseTombstoneSignal(reader.readMessage()); recognized++; }
                else if (field == 14 && wire == 2) { abortMessage = reader.readString(); recognized++; }
                else if (field == 15 && wire == 2) {
                    String cause = parseTombstoneCause(reader.readMessage());
                    if (!cause.isEmpty()) causes.add(cause);
                    recognized++;
                } else if (field == 16 && wire == 2) {
                    TombstoneProtoReader entry = reader.readMessage();
                    long threadMapId = 0L;
                    while (entry.hasRemaining()) {
                        int entryTag = entry.readTag();
                        int entryField = entryTag >>> 3;
                        int entryWire = entryTag & 7;
                        if (entryField == 1 && entryWire == 0) threadMapId = entry.readVarint();
                        else if (entryField == 2 && entryWire == 2) {
                            String thread = parseTombstoneThread(entry.readMessage(), threadMapId == tid);
                            if (!thread.isEmpty()) threads.add(thread);
                        } else entry.skipField(entryTag);
                    }
                    recognized++;
                } else if (field == 17 && wire == 2) {
                    String mapping = parseTombstoneMapping(reader.readMessage());
                    if (!mapping.isEmpty() && mappings.size() < 16) mappings.add(mapping);
                    recognized++;
                } else reader.skipField(tag);
            }
            if (recognized == 0) return 0;
            output.append("Tombstone Android nativo\n");
            if (architecture >= 0) {
                String[] names = {"ARM32", "ARM64", "x86", "x86_64", "RISC-V 64"};
                output.append("ABI: ").append(architecture < names.length ? names[architecture] : "desconocida").append('\n');
            }
            if (!timestamp.isEmpty()) output.append("Hora del tombstone: ").append(timestamp).append('\n');
            if (pid != 0L) output.append("PID: ").append(pid).append('\n');
            if (tid != 0L) output.append("TID que recibió la señal: ").append(tid).append('\n');
            if (!fingerprint.isEmpty()) output.append("Android build: ").append(fingerprint).append('\n');
            if (!signal.isEmpty()) output.append("Señal: ").append(signal).append('\n');
            if (!abortMessage.isEmpty()) output.append("Abort message: ").append(abortMessage).append('\n');
            for (String command : commands) output.append("Proceso: ").append(command).append('\n');
            for (String cause : causes) output.append("Causa: ").append(cause).append('\n');
            for (String thread : threads) output.append(thread);
            if (!mappings.isEmpty()) {
                output.append("Mapeos relevantes para símbolos:\n");
                for (String mapping : mappings) output.append(mapping).append('\n');
            }
            return recognized;
        }
    
        public static String decode(byte[] bytes) {
            if (bytes == null || bytes.length == 0) return "";
            StringBuilder decoded = new StringBuilder();
            try {
                if (parseTombstoneProto(new TombstoneProtoReader(bytes), decoded) > 0) {
                    return decoded.toString();
                }
            } catch (RuntimeException ignored) {
                // Some Android releases wrap the tombstone bytes in a header message.
            }
            try {
                TombstoneProtoReader wrapper = new TombstoneProtoReader(bytes);
                while (wrapper.hasRemaining()) {
                    int tag = wrapper.readTag();
                    int field = tag >>> 3;
                    int wire = tag & 7;
                    if (field == 1 && wire == 2) {
                        StringBuilder inner = new StringBuilder();
                        if (parseTombstoneProto(wrapper.readMessage(), inner) > 0) return inner.toString();
                    } else wrapper.skipField(tag);
                }
            } catch (RuntimeException ignored) {
                // Fall through to the readable-text compatibility path.
            }
            String text = new String(bytes, java.nio.charset.StandardCharsets.UTF_8);
            // Tombstone protobuf is binary and may decode to mostly printable Unicode.
            // Never treat a protobuf header as UTF-8 just because replacement glyphs are printable.
            boolean readable = bytes.length > 0 && bytes[0] != 0x08 && bytes[0] != 0x0a;
            for (int i = 0; readable && i < text.length(); i++) {
                char ch = text.charAt(i);
                if (ch == '\u0000' || ch == '\ufffd'
                        || (ch < 0x20 && ch != '\n' && ch != '\r' && ch != '\t')) readable = false;
            }
            if (readable) return text;
            StringBuilder headerHex = new StringBuilder();
            final char[] hexDigits = "0123456789ABCDEF".toCharArray();
            for (int i = 0; i < Math.min(bytes.length, 48); i++) {
                int value = bytes[i] & 0xff;
                if (i > 0) headerHex.append(' ');
                headerHex.append(hexDigits[value >>> 4]).append(hexDigits[value & 0x0f]);
            }
            return "Android entregó un tombstone protobuf de " + bytes.length
                    + " bytes, pero su esquema no pudo decodificarse en este dispositivo."
                    + "\nCabecera hexadecimal: " + headerHex;
        }
}
