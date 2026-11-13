import type { HTMLAttributes, ButtonHTMLAttributes, SVGAttributes, ReactNode } from "react";

export declare const VERSION: string;
export declare function hexToRgbChannels(value: string): string | null;
export declare const COMPONENTS: readonly string[];

export interface LumenProviderProps extends HTMLAttributes<HTMLDivElement> {
  primary?: string;
  primaryRgb?: string;
  glow?: number;
  density?: number;
  motion?: boolean;
}
export declare function LumenProvider(props: LumenProviderProps): ReactNode;

export interface SimpleProps extends HTMLAttributes<HTMLElement> {
  children?: ReactNode;
}
export declare function Eyebrow(props: SimpleProps): ReactNode;
export declare function Label(props: SimpleProps): ReactNode;
export declare function Title(props: SimpleProps): ReactNode;
export declare function Hint(props: SimpleProps): ReactNode;
export declare function Frame(props: SimpleProps): ReactNode;
export declare function Console(props: SimpleProps): ReactNode;
export declare function Tag(props: SimpleProps): ReactNode;

export interface PanelProps extends HTMLAttributes<HTMLElement> {
  title?: ReactNode;
  aside?: ReactNode;
  frame?: boolean;
  head?: boolean;
  children?: ReactNode;
}
export declare function Panel(props: PanelProps): ReactNode;

export interface SwatchProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  preset: string;
  color: string;
  active?: boolean;
}
export declare function Swatch(props: SwatchProps): ReactNode;

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  active?: boolean;
  children?: ReactNode;
}
export declare function Button(props: ButtonProps): ReactNode;

export interface ScanProps extends HTMLAttributes<HTMLDivElement> {}
export declare function Scan(props: ScanProps): ReactNode;
export declare function DotGrid(props: ScanProps): ReactNode;

export interface MeterProps extends HTMLAttributes<HTMLDivElement> {
  label?: ReactNode;
  value?: number;
}
export declare function Meter(props: MeterProps): ReactNode;

export interface HudProps extends SVGAttributes<SVGSVGElement> {
  value?: number;
}
export declare function Hud(props: HudProps): ReactNode;

export interface ChartProps extends HTMLAttributes<HTMLDivElement> {
  values?: number[];
}
export declare function Chart(props: ChartProps): ReactNode;

export interface KpiProps extends HTMLAttributes<HTMLDivElement> {
  label?: ReactNode;
  value?: ReactNode;
  delta?: ReactNode;
}
export declare function Kpi(props: KpiProps): ReactNode;

export interface StatusProps extends HTMLAttributes<HTMLSpanElement> {
  state?: "ok" | "alert" | "pulse";
  label?: ReactNode;
}
export declare function Status(props: StatusProps): ReactNode;

export interface CrystalProps extends HTMLAttributes<HTMLDivElement> {
  small?: boolean;
}
export declare function Crystal(props: CrystalProps): ReactNode;
