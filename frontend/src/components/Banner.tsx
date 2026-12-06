import type { ReactNode } from "react";

interface Props {
  tone?: "info" | "warn" | "error";
  children: ReactNode;
  action?: ReactNode;
}

export function Banner({ tone = "info", children, action }: Props) {
  return (
    <div className={`banner ${tone}`} role={tone === "error" ? "alert" : "status"}>
      <div>{children}</div>
      {action && <div className="banner-action">{action}</div>}
    </div>
  );
}
