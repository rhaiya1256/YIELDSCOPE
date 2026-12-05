package com.yieldscope.api;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

public record ValuationRequest(
        @NotBlank String isin,
        @NotNull @Valid BondTermsRequest bondTerms,
        @NotNull @Valid YieldFeaturesRequest features
) { }
