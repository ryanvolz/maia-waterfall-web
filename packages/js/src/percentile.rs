// SPDX-FileCopyrightText: Copyright (c) 2026 Massachusetts Institute of Technology
// SPDX-License-Identifier: MIT OR Apache-2.0

//! Percentiles of linear-power samples, expressed in dB.

/// Returns the requested percentile of positive finite linear-power samples,
/// converted to dB. `percentile_fraction` is in `[0, 1]`.
pub(crate) fn percentile_db(
    samples: impl IntoIterator<Item = f32>,
    percentile_fraction: f32,
) -> Option<f32> {
    if !(0.0..=1.0).contains(&percentile_fraction) {
        return None;
    }

    let mut values: Vec<f32> = samples
        .into_iter()
        .filter(|value| value.is_finite() && *value > 0.0)
        .collect();
    if values.is_empty() {
        return None;
    }

    let rank = percentile_fraction * (values.len() - 1) as f32;
    let lower_index = rank.floor() as usize;
    let upper_index = rank.ceil() as usize;
    let fraction = rank - lower_index as f32;

    let upper = {
        let (_, value, _) = values.select_nth_unstable_by(upper_index, |a, b| a.total_cmp(b));
        *value
    };
    let lower = if lower_index == upper_index {
        upper
    } else {
        let (_, value, _) =
            values[..upper_index].select_nth_unstable_by(lower_index, |a, b| a.total_cmp(b));
        *value
    };

    let power = lower + fraction * (upper - lower);
    Some(10.0 * power.log10())
}

#[cfg(test)]
mod tests {
    use super::percentile_db;

    #[test]
    fn calculates_interpolated_percentiles_in_linear_power() {
        let min_db = percentile_db([1.0, 2.0], 0.05).unwrap();
        let max_db = percentile_db([1.0, 2.0], 0.95).unwrap();
        assert!((min_db - 10.0 * 1.05_f32.log10()).abs() < 1e-5);
        assert!((max_db - 10.0 * 1.95_f32.log10()).abs() < 1e-5);
    }

    #[test]
    fn returns_none_for_invalid_percentiles_or_samples() {
        assert_eq!(percentile_db([1.0, 2.0], -0.01), None);
        assert_eq!(percentile_db([1.0, 2.0], 1.01), None);
        assert_eq!(percentile_db([1.0, 2.0], f32::NAN), None);
        assert_eq!(percentile_db([0.0, f32::NAN, f32::INFINITY], 0.5), None);
    }
}
