package com.yieldscope.api;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.List;

public record ValuationResponse(
        Long recordId,
        String isin,
        Double predictedWeightedAverageYieldPct,
        Double lowerYieldPct,
        Double upperYieldPct,
        BigDecimal estimatedCleanPrice,
        BigDecimal lowerPriceBound,
        BigDecimal upperPriceBound,
        String modelVersion,
        Boolean inputOutsideTrainingFeatureRange,
        List<String> outOfRangeFeatures,
        String status,
        String warning,
        Instant createdAt
) { }
