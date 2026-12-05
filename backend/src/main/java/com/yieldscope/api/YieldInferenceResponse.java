package com.yieldscope.api;

import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** Maps the Python FastAPI snake_case response to the Java record explicitly. */
public record YieldInferenceResponse(
        @JsonProperty("model_version") String modelVersion,
        @JsonProperty("predicted_weighted_average_yield_pct") Double predictedWeightedAverageYieldPct,
        @JsonProperty("exploratory_90_percent_interval_yield_pct") Interval interval,
        @JsonProperty("input_outside_training_feature_range") Boolean inputOutsideTrainingFeatureRange,
        @JsonProperty("out_of_range_features") List<String> outOfRangeFeatures,
        String status,
        String warning
) {
    public record Interval(
            @JsonProperty("lower") Double lower,
            @JsonProperty("upper") Double upper
    ) { }
}
