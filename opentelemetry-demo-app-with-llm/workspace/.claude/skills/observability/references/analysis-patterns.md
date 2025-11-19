# Analysis Output Patterns

Structured templates for presenting observability findings efficiently.

## Output Templates

### Finding Format
```
## Finding: [One-sentence summary]

**Evidence**: [Specific value/metric]
**Impact**: [User/business effect]
**Cause**: [Root issue if identified]
**Action**: [Next step]
```

### Query Result Format
```
**Query**: [Query string]
**Result**: [Key number(s)]
**Meaning**: [One-sentence interpretation]
```

## Interpretation Examples

### Single Value
```
**Result**: 42.5
**Status**: 3x baseline (14.2) → investigate
```

### Time Series
```
**Trend**: ↑ 45% over 30min
**Started**: 14:30 UTC
```

### Multiple Series
```
**Top 3**:
1. /users: 1500 req/s (71%)
2. /orders: 450 req/s (21%)
3. /products: 120 req/s (6%)
```

### Multi-Signal Correlation
```
## Root Cause: Database timeout cascade

**Metrics**: 8% error rate (baseline: 0.5%) → 16x
**Logs**: "connection timeout" (80% of errors)
**Traces**: DB spans 1.2s (baseline: 150ms) → 8x
**Conclusion**: Connection pool saturation
```

## Quantification

Express findings with specific numbers:

```
# Impact dimensions
- Magnitude: Percentages, multiples (8%, 3x)
- Rate: Per second/minute (80 errors/sec)
- Scale: Affected count (1000 users)
- Duration: Time span (30 minutes)
```

### Comparison Format
```
**Current**: [value]
**Baseline**: [value]
**Change**: [ratio] → [status]
```

Example:
```
**Current**: p95 = 1.8s
**Baseline**: p95 = 0.4s
**Change**: 4.5x → investigate
```

## Severity Levels

**Critical**: Outage, >50% error rate
**High**: >10% error rate, >3x latency
**Medium**: 1-10% error rate, 2-3x latency
**Low**: <1% error rate, <2x latency

## Analysis Patterns

### Error Analysis
```
**Rate**: [errors/timeframe]
**Distribution**:
  - [Type1]: [%]
  - [Type2]: [%]
**Primary**: [Most common] ([%])
**Cause**: [Root issue]
```

### Latency Analysis
```
**Percentiles**:
- p95: [value] ([comparison])
- p99: [value] ([comparison])
**Bottleneck**: [Component] ([%] of time)
**Cause**: [Issue]
```

### Trend Analysis
```
**Trend**: ↑/↓/→ [magnitude] over [time]
**Started**: [when]
**Velocity**: [rate of change]
```

## Efficiency Guidelines

**Symbols**: ↑ ↓ → instead of words
**Abbreviations**: req/s, p95, p99
**Ratios**: 3x instead of "300% increase"
**Structure**: Bullet points over paragraphs
**Focus**: Lead with conclusion

**Token targets**:
- Simple finding: <50
- Multi-signal: <150
- Full analysis: <500
