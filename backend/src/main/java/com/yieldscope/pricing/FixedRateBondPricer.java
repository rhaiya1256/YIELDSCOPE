package com.yieldscope.pricing;

import java.math.BigDecimal;
import java.math.MathContext;
import java.math.RoundingMode;

/**
 * Deterministic price calculator for a fixed-rate, bullet bond with equal coupon periods.
 * Assumptions: no accrued interest, no stub periods, no call/put options, and coupon
 * periods are equally spaced. Day-count conventions and irregular schedules are not
 * implemented in this first version.
 */
public final class FixedRateBondPricer {
    private static final MathContext MC = new MathContext(20, RoundingMode.HALF_EVEN);
    private static final BigDecimal ONE_HUNDRED = new BigDecimal("100");
    private static final BigDecimal ONE = BigDecimal.ONE;

    public BigDecimal price(
            BigDecimal faceValue,
            BigDecimal annualCouponRatePercent,
            BigDecimal annualYieldPercent,
            int couponPaymentsPerYear,
            int remainingCouponPeriods) {

        validate(faceValue, annualCouponRatePercent, annualYieldPercent,
                couponPaymentsPerYear, remainingCouponPeriods);

        BigDecimal frequency = BigDecimal.valueOf(couponPaymentsPerYear);
        BigDecimal couponRate = annualCouponRatePercent.divide(ONE_HUNDRED, MC);
        BigDecimal yieldRate = annualYieldPercent.divide(ONE_HUNDRED, MC);
        BigDecimal couponPayment = faceValue.multiply(couponRate, MC).divide(frequency, MC);
        BigDecimal periodicYield = yieldRate.divide(frequency, MC);
        BigDecimal discountBase = ONE.add(periodicYield, MC);

        BigDecimal presentValue = BigDecimal.ZERO;
        for (int period = 1; period <= remainingCouponPeriods; period++) {
            BigDecimal cashFlow = couponPayment;
            if (period == remainingCouponPeriods) {
                cashFlow = cashFlow.add(faceValue, MC);
            }
            BigDecimal discountFactor = discountBase.pow(period, MC);
            presentValue = presentValue.add(cashFlow.divide(discountFactor, MC), MC);
        }
        return presentValue.setScale(2, RoundingMode.HALF_UP);
    }

    private void validate(BigDecimal faceValue, BigDecimal couponRate, BigDecimal yield,
                          int frequency, int periods) {
        if (faceValue == null || faceValue.signum() <= 0) {
            throw new IllegalArgumentException("Face value must be greater than zero");
        }
        if (couponRate == null || couponRate.signum() < 0) {
            throw new IllegalArgumentException("Coupon rate cannot be negative or null");
        }
        if (yield == null || yield.signum() < 0) {
            throw new IllegalArgumentException("Yield cannot be negative or null");
        }
        if (!(frequency == 1 || frequency == 2 || frequency == 4 || frequency == 12)) {
            throw new IllegalArgumentException("Coupon frequency must be 1, 2, 4, or 12 per year");
        }
        if (periods <= 0) {
            throw new IllegalArgumentException("Remaining coupon periods must be positive");
        }
    }
}
