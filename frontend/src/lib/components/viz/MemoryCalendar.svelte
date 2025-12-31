<script lang="ts">
  import type { MemoryMatter } from '$lib/stores/matter';

  let { data, onDateClick }: {
    data: MemoryMatter[];
    onDateClick?: (date: string) => void;
  } = $props();

  interface DayData {
    date: string;
    count: number;
    avgToxicity: number;
    avgNutrient: number;
  }

  const dayData = $derived.by(() => {
    const dataMap = new Map<string, DayData>();

    data.forEach(item => {
      const date = item.timestamp_actual;
      if (!dataMap.has(date)) {
        dataMap.set(date, {
          date,
          count: 0,
          avgToxicity: 0,
          avgNutrient: 0
        });
      }
      const day = dataMap.get(date)!;
      day.count++;
      day.avgToxicity = ((day.avgToxicity * (day.count - 1)) + item.toxicity) / day.count;
      day.avgNutrient = ((day.avgNutrient * (day.count - 1)) + item.nutrient_density) / day.count;
    });

    return dataMap;
  });

  // Get date range
  const dateRange = $derived.by(() => {
    if (data.length === 0) return { start: new Date(), end: new Date() };

    const dates = data.map(d => new Date(d.timestamp_actual));
    const start = new Date(Math.min(...dates.map(d => d.getTime())));
    const end = new Date(Math.max(...dates.map(d => d.getTime())));

    // Start from Sunday of the week containing start date
    start.setDate(start.getDate() - start.getDay());

    return { start, end };
  });

  // Generate weeks
  const weeks = $derived.by(() => {
    const result: Date[][] = [];
    const current = new Date(dateRange.start);
    const endTime = dateRange.end.getTime();

    while (current.getTime() <= endTime) {
      const week: Date[] = [];
      for (let i = 0; i < 7; i++) {
        week.push(new Date(current));
        current.setDate(current.getDate() + 1);
      }
      result.push(week);
    }

    return result;
  });

  function formatDate(date: Date): string {
    return date.toISOString().split('T')[0];
  }

  function getDayColor(date: Date): string {
    const dateStr = formatDate(date);
    const day = dayData.get(dateStr);

    if (!day || day.count === 0) return 'var(--surface-1)';

    // Color based on count intensity
    const maxCount = Math.max(...Array.from(dayData.values()).map(d => d.count));
    const intensity = day.count / maxCount;

    if (intensity > 0.75) return '#5ccfe6';
    if (intensity > 0.5) return '#41b5a0';
    if (intensity > 0.25) return '#2d3f5f';
    return '#1a2332';
  }

  function getDayTooltip(date: Date): string {
    const dateStr = formatDate(date);
    const day = dayData.get(dateStr);

    if (!day || day.count === 0) {
      return `${date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}\nNo entries`;
    }

    return `${date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}\n${day.count} ${day.count === 1 ? 'entry' : 'entries'}\nAvg T:${day.avgToxicity.toFixed(1)} N:${day.avgNutrient.toFixed(1)}`;
  }

  function handleDayClick(date: Date) {
    if (onDateClick) {
      onDateClick(formatDate(date));
    }
  }

  const monthLabels = $derived.by(() => {
    const labels: { month: string; weekIndex: number }[] = [];
    let lastMonth = -1;

    weeks.forEach((week, weekIndex) => {
      const monthStart = week[0];
      const month = monthStart.getMonth();

      if (month !== lastMonth && weekIndex > 0) {
        labels.push({
          month: monthStart.toLocaleDateString('en-US', { month: 'short' }),
          weekIndex
        });
        lastMonth = month;
      } else if (weekIndex === 0) {
        labels.push({
          month: monthStart.toLocaleDateString('en-US', { month: 'short' }),
          weekIndex: 0
        });
        lastMonth = month;
      }
    });

    return labels;
  });

  const weekdays = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
</script>

<div class="memory-calendar">
  <div class="calendar-header">
    <div class="legend">
      <span class="legend-label">Less</span>
      <div class="legend-boxes">
        <div class="legend-box" style="background: var(--surface-1)"></div>
        <div class="legend-box" style="background: #1a2332"></div>
        <div class="legend-box" style="background: #2d3f5f"></div>
        <div class="legend-box" style="background: #41b5a0"></div>
        <div class="legend-box" style="background: #5ccfe6"></div>
      </div>
      <span class="legend-label">More</span>
    </div>
  </div>

  <div class="calendar-grid">
    <div class="month-labels">
      {#each monthLabels as { month, weekIndex }}
        <div class="month-label" style="grid-column: {weekIndex + 2}">
          {month}
        </div>
      {/each}
    </div>

    <div class="weekday-labels">
      {#each weekdays as day, i}
        {#if i % 2 === 1}
          <div class="weekday-label" style="grid-row: {i + 2}">
            {day}
          </div>
        {/if}
      {/each}
    </div>

    <div class="weeks">
      {#each weeks as week, weekIndex}
        <div class="week">
          {#each week as date, dayIndex}
            <button
              class="day"
              style="background: {getDayColor(date)}"
              title={getDayTooltip(date)}
              onclick={() => handleDayClick(date)}
            >
            </button>
          {/each}
        </div>
      {/each}
    </div>
  </div>
</div>

<style>
  .memory-calendar {
    width: 100%;
    max-width: 100%;
    padding: var(--space-3);
    overflow-x: auto;
    overflow-y: hidden;
  }

  .calendar-header {
    display: flex;
    justify-content: flex-end;
    margin-bottom: var(--space-3);
  }

  .legend {
    display: flex;
    align-items: center;
    gap: var(--space-2);
  }

  .legend-label {
    font-size: var(--text-xs);
    color: var(--text-ghost);
  }

  .legend-boxes {
    display: flex;
    gap: 3px;
  }

  .legend-box {
    width: 12px;
    height: 12px;
    border-radius: 2px;
    border: 1px solid var(--border-subtle);
  }

  .calendar-grid {
    position: relative;
  }

  .month-labels {
    display: flex;
    margin-bottom: var(--space-2);
    margin-left: 40px;
  }

  .month-label {
    font-size: var(--text-xs);
    color: var(--text-secondary);
    white-space: nowrap;
  }

  .weekday-labels {
    position: absolute;
    left: 0;
    top: 24px;
  }

  .weekday-label {
    font-size: var(--text-xs);
    color: var(--text-ghost);
    height: 14px;
    line-height: 14px;
  }

  .weeks {
    display: flex;
    gap: 3px;
    margin-left: 40px;
  }

  .week {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .day {
    width: 12px;
    height: 12px;
    border-radius: 2px;
    border: 1px solid var(--border-subtle);
    cursor: pointer;
    transition: all var(--duration-fast) var(--ease-water);
    padding: 0;
  }

  .day:hover {
    transform: scale(1.5);
    border-color: var(--glow-cyan);
    z-index: 10;
  }

  @media (max-width: 768px) {
    .memory-calendar {
      padding: var(--space-2);
    }

    .day {
      width: 10px;
      height: 10px;
    }

    .weekday-labels {
      display: none;
    }

    .weeks {
      margin-left: 0;
    }
  }
</style>
