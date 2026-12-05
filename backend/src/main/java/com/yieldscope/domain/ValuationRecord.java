package com.yieldscope.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Lob;
import jakarta.persistence.Table;

import java.math.BigDecimal;
import java.time.Instant;

@Entity
@Table(name = "valuation_records")
public class ValuationRecord {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 16)
    private String isin;

    @Column(nullable = false)
    private Double predictedYieldPct;

    @Column(nullable = false)
    private Double lowerYieldPct;

    @Column(nullable = false)
    private Double upperYieldPct;

    @Column(nullable = false, precision = 18, scale = 2)
    private BigDecimal estimatedCleanPrice;

    @Column(nullable = false, precision = 18, scale = 2)
    private BigDecimal lowerPriceBound;

    @Column(nullable = false, precision = 18, scale = 2)
    private BigDecimal upperPriceBound;

    @Column(nullable = false, length = 40)
    private String modelVersion;

    @Column(nullable = false)
    private Boolean outsideTrainingRange;

    @Lob
    private String outOfRangeFeatures;

    @Column(nullable = false, length = 40)
    private String status;

    @Lob
    private String warning;

    @Column(nullable = false)
    private Instant createdAt;

    protected ValuationRecord() { }

    public ValuationRecord(String isin, Double predictedYieldPct, Double lowerYieldPct,
                           Double upperYieldPct, BigDecimal estimatedCleanPrice,
                           BigDecimal lowerPriceBound, BigDecimal upperPriceBound,
                           String modelVersion, Boolean outsideTrainingRange,
                           String outOfRangeFeatures, String status, String warning) {
        this.isin = isin;
        this.predictedYieldPct = predictedYieldPct;
        this.lowerYieldPct = lowerYieldPct;
        this.upperYieldPct = upperYieldPct;
        this.estimatedCleanPrice = estimatedCleanPrice;
        this.lowerPriceBound = lowerPriceBound;
        this.upperPriceBound = upperPriceBound;
        this.modelVersion = modelVersion;
        this.outsideTrainingRange = outsideTrainingRange;
        this.outOfRangeFeatures = outOfRangeFeatures;
        this.status = status;
        this.warning = warning;
        this.createdAt = Instant.now();
    }

    public Long getId() { return id; }
    public String getIsin() { return isin; }
    public Double getPredictedYieldPct() { return predictedYieldPct; }
    public Double getLowerYieldPct() { return lowerYieldPct; }
    public Double getUpperYieldPct() { return upperYieldPct; }
    public BigDecimal getEstimatedCleanPrice() { return estimatedCleanPrice; }
    public BigDecimal getLowerPriceBound() { return lowerPriceBound; }
    public BigDecimal getUpperPriceBound() { return upperPriceBound; }
    public String getModelVersion() { return modelVersion; }
    public Boolean getOutsideTrainingRange() { return outsideTrainingRange; }
    public String getOutOfRangeFeatures() { return outOfRangeFeatures; }
    public String getStatus() { return status; }
    public String getWarning() { return warning; }
    public Instant getCreatedAt() { return createdAt; }
}
