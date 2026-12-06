/** "Sat, Dec 12" (adds the year when it isn't this year). Game dates are plain YYYY-MM-DD. */
export function formatGameDate(iso: string | null): string {
  if (!iso) return "No date";
  const date = new Date(`${iso}T00:00:00`);
  const sameYear = date.getFullYear() === new Date().getFullYear();
  return date.toLocaleDateString(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric",
    ...(sameYear ? {} : { year: "numeric" }),
  });
}
