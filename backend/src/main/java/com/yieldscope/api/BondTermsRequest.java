package com.yieldscope.api;

import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;

import java.math.BigDecimal;

public record BondTermsRequest(
        @NotNull @DecimalMin(value = "0.01") BigDecimal faceValue,
        @NotNull @DecimalMin(value = "0.00") BigDecimal annualCouponRatePercent,
        @Min(1) int couponPaymentsPerYear,
        @Min(1) int remainingCouponPeriods
) {
    public BondTermsRequest {
        if (!(couponPaymentsPerYear == 1 || couponPaymentsPerYear == 2
                || couponPaymentsPerYear == 4 || couponPaymentsPerYear == 12)) {
            throw new IllegalArgumentException("Coupon frequency must be 1, 2, 4, or 12 per year");
        }
    }
}
