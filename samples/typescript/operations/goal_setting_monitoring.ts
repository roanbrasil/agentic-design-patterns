/**
 * Goal Setting & Monitoring Pattern — KPI/SLO tracking + drift alert.
 *
 * Continuously records operational KPI observations against explicit SLO
 * targets and emits structured drift alerts when metrics breach thresholds.
 */

export interface SloTarget {
  metric: string;
  minValue?: number;
  maxValue?: number;
}

export interface DriftAlert {
  metric: string;
  observed: number;
  bound: string;
  severity: "warning" | "critical";
}

export class GoalMonitor {
  private readonly targets = new Map<string, SloTarget>();
  private readonly history = new Map<string, number[]>();

  defineSlo(target: SloTarget): void {
    this.targets.set(target.metric, target);
  }

  record(metric: string, value: number): DriftAlert | null {
    const samples = this.history.get(metric) ?? [];
    samples.push(value);
    this.history.set(metric, samples);

    const target = this.targets.get(metric);
    if (!target) return null;

    if (target.minValue !== undefined && value < target.minValue) {
      const deficitRatio = (target.minValue - value) / Math.max(Math.abs(target.minValue), 1);
      return {
        metric,
        observed: value,
        bound: `>= ${target.minValue}`,
        severity: deficitRatio > 0.15 ? "critical" : "warning",
      };
    }

    if (target.maxValue !== undefined && value > target.maxValue) {
      const excessRatio = (value - target.maxValue) / Math.max(Math.abs(target.maxValue), 1);
      return {
        metric,
        observed: value,
        bound: `<= ${target.maxValue}`,
        severity: excessRatio > 0.15 ? "critical" : "warning",
      };
    }

    return null;
  }

  getAverage(metric: string): number {
    const samples = this.history.get(metric) ?? [];
    if (samples.length === 0) return 0;
    return samples.reduce((a, b) => a + b, 0) / samples.length;
  }
}
