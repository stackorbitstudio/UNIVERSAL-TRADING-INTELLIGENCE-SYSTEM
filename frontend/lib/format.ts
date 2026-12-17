
const DEFAULT_LOCALE = "en-US";

function isValidNumber(value: number): boolean {
  return Number.isFinite(value);
}

// ------------------------------------------
// PRICE FORMATTING
// ------------------------------------------

export function formatPrice(
  value: number,
  maximumFractionDigits = 8
): string {
  if (!isValidNumber(value)) {
    return "N/A";
  }

  return new Intl.NumberFormat(DEFAULT_LOCALE, {
    minimumFractionDigits: 2,
    maximumFractionDigits,
  }).format(value);
}

// ------------------------------------------
// PERCENTAGE FORMATTING
// ------------------------------------------

export function formatPercent(
  value: number,
  digits = 2,
  showPositiveSign = true
): string {
  if (!isValidNumber(value)) {
    return "N/A";
  }

  const sign =
    showPositiveSign && value > 0 ? "+" : "";

  return `${sign}${value.toFixed(digits)}%`;
}

// ------------------------------------------
// CURRENCY FORMATTING
// ------------------------------------------

export function formatCurrency(
  value: number,
  currency = "USD",
  locale = DEFAULT_LOCALE
): string {
  if (!isValidNumber(value)) {
    return "N/A";
  }

  try {
    return new Intl.NumberFormat(locale, {
      style: "currency",
      currency,
      maximumFractionDigits: 2,
    }).format(value);
  } catch {
    return `${currency} ${value.toFixed(2)}`;
  }
}

// ------------------------------------------
// COMPACT NUMBER FORMATTING
// ------------------------------------------

export function formatCompactNumber(
  value: number,
  digits = 2
): string {
  if (!isValidNumber(value)) {
    return "N/A";
  }

  return new Intl.NumberFormat(DEFAULT_LOCALE, {
    notation: "compact",
    maximumFractionDigits: digits,
  }).format(value);
}

// ------------------------------------------
// VOLUME FORMATTING
// ------------------------------------------

export function formatVolume(value: number): string {
  if (!isValidNumber(value)) {
    return "N/A";
  }

  return formatCompactNumber(value, 2);
}

// ------------------------------------------
// DATE FORMATTING
// ------------------------------------------

export function formatDate(
  value: string | number | Date,
  locale = DEFAULT_LOCALE
): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "N/A";
  }

  return new Intl.DateTimeFormat(locale, {
    year: "numeric",
    month: "short",
    day: "2-digit",
  }).format(date);
}

// ------------------------------------------
// DATE AND TIME FORMATTING
// ------------------------------------------

export function formatDateTime(
  value: string | number | Date,
  locale = DEFAULT_LOCALE
): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "N/A";
  }

  return new Intl.DateTimeFormat(locale, {
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  }).format(date);
}

// ------------------------------------------
// TIME FORMATTING
// ------------------------------------------

export function formatTime(
  value: string | number | Date,
  locale = DEFAULT_LOCALE
): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "N/A";
  }

  return new Intl.DateTimeFormat(locale, {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  }).format(date);
}

// ------------------------------------------
// RISK / REWARD FORMATTING
// ------------------------------------------

export function formatRiskReward(
  value: number
): string {
  if (!isValidNumber(value) || value <= 0) {
    return "N/A";
  }

  return `1:${value.toFixed(2)}`;
}

// ------------------------------------------
// INTEGER FORMATTING
// ------------------------------------------

export function formatInteger(value: number): string {
  if (!isValidNumber(value)) {
    return "N/A";
  }

  return new Intl.NumberFormat(DEFAULT_LOCALE, {
    maximumFractionDigits: 0,
  }).format(value);
}

// ------------------------------------------
// SAFE TEXT FORMATTING
// ------------------------------------------

export function formatLabel(
  value: string | null | undefined,
  fallback = "Not available"
): string {
  const normalized = value?.trim();

  return normalized ? normalized : fallback;
}

// ------------------------------------------
// DURATION FORMATTING
// ------------------------------------------

export function formatDuration(
  milliseconds: number
): string {
  if (!isValidNumber(milliseconds) || milliseconds < 0) {
    return "N/A";
  }

  const totalSeconds = Math.floor(milliseconds / 1000);

  const days = Math.floor(totalSeconds / 86400);
  const hours = Math.floor((totalSeconds % 86400) / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;

  const parts: string[] = [];

  if (days > 0) parts.push(`${days}d`);
  if (hours > 0) parts.push(`${hours}h`);
  if (minutes > 0) parts.push(`${minutes}m`);

  if (seconds > 0 || parts.length === 0) {
    parts.push(`${seconds}s`);
  }

  return parts.join(" ");
}
