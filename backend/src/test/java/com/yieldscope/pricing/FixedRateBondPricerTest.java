package com.yieldscope.pricing;

import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class FixedRateBondPricerTest {
    private final FixedRateBondPricer pricer = new FixedRateBondPricer();

    @Test
    void pricesAnnualCouponBondAtDiscountWhenYieldExceedsCoupon() {
        BigDecimal price = pricer.price(
                new BigDecimal("10000"), new BigDecimal("8"),
                new BigDecimal("10"), 1, 5);
        assertEquals(new BigDecimal("9241.84"), price);
    }

    @Test
    void pricesAtParWhenCouponEqualsYield() {
        BigDecimal price = pricer.price(
                new BigDecimal("10000"), new BigDecimal("8"),
                new BigDecimal("8"), 1, 5);
        assertEquals(new BigDecimal("10000.00"), price);
    }

    @Test
    void priceFallsAsYieldRises() {
        BigDecimal atSix = pricer.price(new BigDecimal("10000"), new BigDecimal("8"), new BigDecimal("6"), 1, 5);
        BigDecimal atEight = pricer.price(new BigDecimal("10000"), new BigDecimal("8"), new BigDecimal("8"), 1, 5);
        BigDecimal atTen = pricer.price(new BigDecimal("10000"), new BigDecimal("8"), new BigDecimal("10"), 1, 5);
        assertTrue(atSix.compareTo(atEight) > 0);
        assertTrue(atEight.compareTo(atTen) > 0);
    }

    @Test
    void rejectsUnsupportedCouponFrequency() {
        assertThrows(IllegalArgumentException.class, () -> pricer.price(
                new BigDecimal("10000"), new BigDecimal("8"),
                new BigDecimal("8"), 3, 5));
    }
}
