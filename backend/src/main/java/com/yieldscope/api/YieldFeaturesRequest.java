package com.yieldscope.api;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.PositiveOrZero;

public record YieldFeaturesRequest(
        @JsonProperty("previous_yield_pct")
        @NotNull Double previousYieldPct,

        @JsonProperty("previous_price_rs")
        Double previousPriceRs,

        @JsonProperty("previous_total_trade_value_lakhs")
        Double previousTotalTradeValueLakhs,

        @JsonProperty("days_since_previous_trade")
        @PositiveOrZero Double daysSincePreviousTrade,

        @JsonProperty("prior_observation_count")
        @PositiveOrZero Double priorObservationCount,

        @JsonProperty("prior_5obs_mean_yield_pct")
        Double prior5obsMeanYieldPct,

        @JsonProperty("prior_5obs_std_yield_pct")
        @PositiveOrZero Double prior5obsStdYieldPct,

        @JsonProperty("prior_5obs_mean_price_rs")
        Double prior5obsMeanPriceRs,

        @JsonProperty("prior_5obs_mean_trade_value_lakhs")
        Double prior5obsMeanTradeValueLakhs
) { }
