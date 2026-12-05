package com.yieldscope.service;

import tools.jackson.databind.json.JsonMapper;
import com.yieldscope.api.ValuationRequest;
import com.yieldscope.api.ValuationResponse;
import com.yieldscope.api.YieldFeaturesRequest;
import com.yieldscope.api.YieldInferenceResponse;
import com.yieldscope.domain.ValuationRecord;
import com.yieldscope.pricing.FixedRateBondPricer;
import com.yieldscope.repository.ValuationRecordRepository;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.io.IOException;
import java.math.BigDecimal;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Arrays;
import java.util.List;

@Service
public class ValuationService {
    private final HttpClient mlHttpClient;
    private final JsonMapper objectMapper;
    private final String mlBaseUrl;
    private final ValuationRecordRepository repository;
    private final FixedRateBondPricer bondPricer = new FixedRateBondPricer();

    public ValuationService(
            JsonMapper objectMapper,
            ValuationRecordRepository repository,
            @Value("${yieldscope.ml.base-url:http://127.0.0.1:8000}") String mlBaseUrl) {
        this.objectMapper = objectMapper;
        this.repository = repository;
        this.mlBaseUrl = mlBaseUrl.replaceAll("/+$", "");
        this.mlHttpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(5))
                .build();
    }

    @Transactional
    public ValuationResponse estimate(String isin, ValuationRequest request) {
        if (request.features() == null) {
            throw new IllegalArgumentException("Valuation request must include a non-null 'features' object");
        }
        if (request.bondTerms() == null) {
            throw new IllegalArgumentException("Valuation request must include non-null 'bondTerms'");
        }

        YieldInferenceResponse prediction = requestPrediction(request.features());
        if (prediction == null || prediction.interval() == null
                || prediction.predictedWeightedAverageYieldPct() == null
                || prediction.interval().lower() == null || prediction.interval().upper() == null) {
            throw new MlServiceUnavailableException("The ML service returned an incomplete prediction", null);
        }

        BigDecimal face = request.bondTerms().faceValue();
        BigDecimal coupon = request.bondTerms().annualCouponRatePercent();
        int frequency = request.bondTerms().couponPaymentsPerYear();
        int periods = request.bondTerms().remainingCouponPeriods();

        BigDecimal estimatedPrice = bondPricer.price(face, coupon,
                BigDecimal.valueOf(prediction.predictedWeightedAverageYieldPct()), frequency, periods);
        // Bond price moves inversely to yield: the upper-yield endpoint gives the lower price.
        BigDecimal lowerPrice = bondPricer.price(face, coupon,
                BigDecimal.valueOf(prediction.interval().upper()), frequency, periods);
        BigDecimal upperPrice = bondPricer.price(face, coupon,
                BigDecimal.valueOf(prediction.interval().lower()), frequency, periods);

        String outOfRange = prediction.outOfRangeFeatures() == null
                ? "" : String.join(",", prediction.outOfRangeFeatures());
        ValuationRecord record = new ValuationRecord(
                isin,
                prediction.predictedWeightedAverageYieldPct(),
                prediction.interval().lower(),
                prediction.interval().upper(),
                estimatedPrice,
                lowerPrice,
                upperPrice,
                prediction.modelVersion(),
                Boolean.TRUE.equals(prediction.inputOutsideTrainingFeatureRange()),
                outOfRange,
                prediction.status(),
                prediction.warning()
        );
        ValuationRecord saved = repository.save(record);
        return toResponse(saved, prediction.outOfRangeFeatures());
    }

    /** Sends a concrete UTF-8 JSON request body using the JDK HTTP client. */
    private YieldInferenceResponse requestPrediction(YieldFeaturesRequest features) {
        try {
            String jsonBody = toMlRequestJson(features);
            HttpRequest request = HttpRequest.newBuilder()
                    .uri(URI.create(mlBaseUrl + "/api/v1/yield-estimates"))
                    .timeout(Duration.ofSeconds(15))
                    .header("Content-Type", "application/json; charset=utf-8")
                    .header("Accept", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(jsonBody, StandardCharsets.UTF_8))
                    .build();

            HttpResponse<String> response = mlHttpClient.send(
                    request, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));

            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new MlServiceUnavailableException(
                        "ML inference service returned HTTP " + response.statusCode() + ": " + response.body(), null);
            }
            return objectMapper.readValue(response.body(), YieldInferenceResponse.class);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new MlServiceUnavailableException("Interrupted while waiting for ML inference service", ex);
        } catch (IOException | IllegalArgumentException ex) {
            throw new MlServiceUnavailableException(
                    "Could not send or parse ML inference response: " + ex.getMessage(), ex);
        }
    }

    private String toMlRequestJson(YieldFeaturesRequest f) {
        StringBuilder json = new StringBuilder(384).append('{');
        appendNumber(json, "previous_yield_pct", f.previousYieldPct(), true);
        appendNumber(json, "previous_price_rs", f.previousPriceRs(), false);
        appendNumber(json, "previous_total_trade_value_lakhs", f.previousTotalTradeValueLakhs(), false);
        appendNumber(json, "days_since_previous_trade", f.daysSincePreviousTrade(), false);
        appendNumber(json, "prior_observation_count", f.priorObservationCount(), false);
        appendNumber(json, "prior_5obs_mean_yield_pct", f.prior5obsMeanYieldPct(), false);
        appendNumber(json, "prior_5obs_std_yield_pct", f.prior5obsStdYieldPct(), false);
        appendNumber(json, "prior_5obs_mean_price_rs", f.prior5obsMeanPriceRs(), false);
        appendNumber(json, "prior_5obs_mean_trade_value_lakhs", f.prior5obsMeanTradeValueLakhs(), false);
        return json.append('}').toString();
    }

    private void appendNumber(StringBuilder json, String name, Double value, boolean first) {
        if (!first) json.append(',');
        json.append('"').append(name).append("\":");
        if (value == null) {
            json.append("null");
        } else {
            if (!Double.isFinite(value)) {
                throw new IllegalArgumentException("Feature '" + name + "' must be a finite number");
            }
            json.append(value);
        }
    }

    @Transactional(readOnly = true)
    public ValuationResponse getById(Long id) {
        ValuationRecord record = repository.findById(id)
                .orElseThrow(() -> new ValuationNotFoundException(id));
        return toResponse(record, fromStoredList(record.getOutOfRangeFeatures()));
    }

    private ValuationResponse toResponse(ValuationRecord record, List<String> features) {
        return new ValuationResponse(
                record.getId(), record.getIsin(), record.getPredictedYieldPct(),
                record.getLowerYieldPct(), record.getUpperYieldPct(),
                record.getEstimatedCleanPrice(), record.getLowerPriceBound(),
                record.getUpperPriceBound(), record.getModelVersion(),
                record.getOutsideTrainingRange(), features, record.getStatus(),
                record.getWarning(), record.getCreatedAt()
        );
    }

    private List<String> fromStoredList(String value) {
        if (value == null || value.isBlank()) return List.of();
        return Arrays.stream(value.split(",")).filter(item -> !item.isBlank()).toList();
    }
}
