interface Props {
  size?: number;
}

/** stats.io mark: a half court (key + arc) inside a rounded square, plus the wordmark. */
export function Logo({ size = 22 }: Props) {
  return (
    <span className="logo">
      <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
        <rect x="1" y="1" width="22" height="22" rx="6" fill="currentColor" />
        <path
          d="M5 22.5a7 7 0 0 1 14 0M9.5 22.5v-7h5v7"
          fill="none"
          stroke="var(--logo-ink, #fff)"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
      </svg>
      <span className="logo-word">stats.io</span>
    </span>
  );
}
