//! Portable, deterministic player-survival rules.
//!
//! Android/C++ owns world collision and presentation. Rust owns the portable
//! resource tick so simulation rules can be tested without an EGL or JNI runtime.

#[repr(C)]
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct MfSurvivalState {
    pub health: f32,
    pub hunger: f32,
    pub exhaustion: f32,
    pub starvation_timer: f32,
    pub regeneration_timer: f32,
    pub hostile_damage_cooldown: f32,
}

fn bounded(value: f32, fallback: f32, maximum: f32) -> f32 {
    if value.is_finite() {
        value.clamp(0.0, maximum)
    } else {
        fallback
    }
}

fn exhaustion_rate(activity: u8) -> f32 {
    match activity {
        1 => 0.020, // walking
        2 => 0.035, // sprinting
        3 => 0.012, // crouching
        _ => 0.0012, // idle / unknown activity
    }
}

/// Advance one bounded survival tick and return damage caused by starvation.
///
/// `activity`: 0 idle, 1 walking, 2 sprinting, 3 crouching.
/// The caller applies returned damage through the shared armor/death path.
pub fn step(
    state: &mut MfSurvivalState,
    delta_seconds: f32,
    survival_enabled: bool,
    activity: u8,
) -> f32 {
    let dt = if delta_seconds.is_finite() {
        delta_seconds.clamp(0.0, 0.05)
    } else {
        0.0
    };

    state.health = bounded(state.health, 20.0, 20.0);
    state.hunger = bounded(state.hunger, 20.0, 20.0);
    // A valid runtime tick leaves exhaustion below one; constrain corrupted
    // transient state so a malformed value can never trigger an unbounded loop.
    state.exhaustion = bounded(state.exhaustion, 0.0, 1.0);
    state.starvation_timer = bounded(state.starvation_timer, 0.0, 8.0);
    state.regeneration_timer = bounded(state.regeneration_timer, 0.0, 4.0);
    state.hostile_damage_cooldown = bounded(state.hostile_damage_cooldown, 0.0, 10.0);

    if survival_enabled && state.hunger > 0.0 {
        state.exhaustion += dt * exhaustion_rate(activity);
        if state.exhaustion >= 1.0 {
            state.exhaustion -= 1.0;
            state.hunger = (state.hunger - 1.0).max(0.0);
        }
    }

    if state.health > 0.0 && state.hunger >= 18.0 && state.health < 20.0 {
        state.regeneration_timer += dt;
        if state.regeneration_timer >= 4.0 {
            state.regeneration_timer %= 4.0;
            state.health = (state.health + 1.0).min(20.0);
            state.hunger = (state.hunger - 1.0).max(0.0);
        }
    } else {
        state.regeneration_timer = 0.0;
    }

    let mut starvation_damage = 0.0;
    if survival_enabled && state.health > 0.0 && state.hunger <= 0.0 {
        state.starvation_timer += dt;
        if state.starvation_timer >= 8.0 {
            state.starvation_timer %= 8.0;
            starvation_damage = 1.0;
        }
    } else {
        state.starvation_timer = 0.0;
    }

    state.hostile_damage_cooldown =
        (state.hostile_damage_cooldown - dt).max(0.0);

    starvation_damage
}

#[cfg(test)]
mod tests {
    use super::*;

    fn run_ticks(
        state: &mut MfSurvivalState,
        count: usize,
        survival_enabled: bool,
        activity: u8,
    ) -> f32 {
        let mut damage = 0.0;
        for _ in 0..count {
            damage += step(state, 0.05, survival_enabled, activity);
        }
        damage
    }

    #[test]
    fn sprinting_consumes_more_hunger_than_walking_and_crouching() {
        let mut walking = MfSurvivalState {
            health: 20.0,
            hunger: 20.0,
            ..Default::default()
        };
        let mut sprinting = walking;
        let mut crouching = walking;

        run_ticks(&mut walking, 1600, true, 1);
        run_ticks(&mut sprinting, 1600, true, 2);
        run_ticks(&mut crouching, 1600, true, 3);

        assert_eq!(walking.hunger, 19.0);
        assert_eq!(sprinting.hunger, 18.0);
        assert_eq!(crouching.hunger, 20.0);
    }

    #[test]
    fn regeneration_requires_food_and_costs_one_hunger_point() {
        let mut state = MfSurvivalState {
            health: 15.0,
            hunger: 18.0,
            ..Default::default()
        };
        run_ticks(&mut state, 81, true, 0);
        assert_eq!(state.health, 16.0);
        assert!((state.hunger - 17.0).abs() < 0.01);
    }

    #[test]
    fn starvation_damage_is_emitted_once_per_eight_seconds() {
        let mut state = MfSurvivalState {
            health: 10.0,
            hunger: 0.0,
            ..Default::default()
        };
        let damage = run_ticks(&mut state, 161, true, 0);
        assert_eq!(damage, 1.0);
        assert!(state.health > 0.0);
        assert!(state.starvation_timer < 0.1);
    }

    #[test]
    fn peaceful_mode_never_drains_hunger_or_applies_starvation_damage() {
        let mut state = MfSurvivalState {
            health: 10.0,
            hunger: 0.0,
            ..Default::default()
        };
        let damage = run_ticks(&mut state, 400, false, 2);
        assert_eq!(damage, 0.0);
        assert_eq!(state.health, 10.0);
        assert_eq!(state.hunger, 0.0);
        assert_eq!(state.starvation_timer, 0.0);
    }

    #[test]
    fn invalid_state_values_and_delta_are_sanitized_without_nan_output() {
        let mut state = MfSurvivalState {
            health: f32::NAN,
            hunger: f32::INFINITY,
            exhaustion: f32::NAN,
            starvation_timer: -10.0,
            regeneration_timer: f32::NAN,
            hostile_damage_cooldown: f32::NAN,
        };
        let damage = step(&mut state, f32::NAN, true, 2);
        assert_eq!(damage, 0.0);
        assert_eq!(state.health, 20.0);
        assert_eq!(state.hunger, 20.0);
        assert_eq!(state.exhaustion, 0.0);
        assert_eq!(state.starvation_timer, 0.0);
        assert_eq!(state.regeneration_timer, 0.0);
        assert_eq!(state.hostile_damage_cooldown, 0.0);
        assert!(state.health.is_finite() && state.hunger.is_finite());
    }

    #[test]
    fn long_frames_are_clamped_to_fifty_milliseconds() {
        let mut state = MfSurvivalState {
            health: 10.0,
            hunger: 20.0,
            ..Default::default()
        };
        let damage = step(&mut state, 10.0, true, 2);
        assert_eq!(damage, 0.0);
        assert!(state.exhaustion < 0.01);
        assert_eq!(state.hunger, 20.0);
    }
}
