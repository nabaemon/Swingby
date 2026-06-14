from __future__ import annotations

import base64
from html import escape
from pathlib import Path

from build_ground_service_public import (
    MOVES,
    PAGES as PUBLIC_PAGES,
    STRATEGY_ROWS,
    google_directions_url,
    google_embed_url,
    google_search_url,
    overview_map_data_url,
    phase_map_data_url,
)
from build_swingby_schedule import make_regulation_docs


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
WORK = ROOT / "work"
OPS_LOGO = WORK / "swingby_icon_white_transparent_no_line.png"
OUTPUT = OUT / "tour_de_fukushima_2026_swingby_schedule_navy_lime_ops.html"
STRATEGY_OUTPUT = OUT / "tour_de_fukushima_2026_ground_service_strategy_navy_lime_ops.html"

OPS_PAGES = {
    "main": OUTPUT.name,
    "strategy": STRATEGY_OUTPUT.name,
    "move_m01": "tour_de_fukushima_2026_ground_service_move_m01_navy_lime_ops.html",
    "move_00": "tour_de_fukushima_2026_ground_service_move_00_navy_lime_ops.html",
    "move_01": "tour_de_fukushima_2026_ground_service_move_01_navy_lime_ops.html",
    "move_02": "tour_de_fukushima_2026_ground_service_move_02_navy_lime_ops.html",
    "move_03": "tour_de_fukushima_2026_ground_service_move_03_navy_lime_ops.html",
}

MOVE_ROUTE_DURATION_LABELS = {
    "move_m01": "約20-25分",
    "move_00": "約90分枠",
    "move_01": "約63分枠",
    "move_02": "約56分枠",
    "move_03": "約97分枠",
}

DISCORD_INVITE_URL = "https://discord.gg/rUUjp5B3"


def make_ops_logo_data_url() -> str:
    data = base64.b64encode(OPS_LOGO.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{data}"


def css() -> str:
    return """
    :root {
      --white: #ffffff;
      --page: #f4f7fa;
      --navy: #07152d;
      --navy-2: #10233f;
      --navy-3: #183153;
      --lime: #b7f31d;
      --discord: #5865f2;
      --lime-2: #7db20f;
      --ink: #111827;
      --muted: #667085;
      --line: #d8e0ea;
      --soft: #eef3f7;
      --amber: #a15c0a;
      --shadow: 0 14px 36px rgba(7, 21, 45, .08);
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      background: var(--page);
      color: var(--ink);
      font-family: "Segoe UI", "Yu Gothic", "Hiragino Kaku Gothic ProN", Meiryo, sans-serif;
      font-size: 15px;
      line-height: 1.65;
    }
    a { color: inherit; }
    .wrap { width: min(1180px, calc(100% - 36px)); margin: 0 auto; }
    .topbar {
      position: sticky;
      top: 0;
      z-index: 20;
      background: var(--navy);
      color: var(--white);
      border-bottom: 4px solid var(--lime);
    }
    .topbar-inner {
      min-height: 72px;
      display: flex;
      align-items: center;
      justify-content: flex-start;
      gap: 22px;
      padding: 10px 0;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 14px;
      text-decoration: none;
      min-width: 260px;
    }
    .brand img {
      width: 48px;
      height: 48px;
      object-fit: contain;
      background: transparent;
      border-radius: 0;
      padding: 0;
    }
    .brand small, .section-label, .metric small, .table-caption {
      display: block;
      color: #aeb9c8;
      font-size: 12px;
      font-weight: 700;
    }
    .brand strong { display: block; font-size: 17px; line-height: 1.25; }
    .nav {
      display: flex;
      align-items: center;
      justify-content: flex-start;
      gap: 10px;
      flex: 1 1 auto;
      min-width: 0;
      overflow-x: auto;
      padding-bottom: 2px;
    }
    .nav-main-group {
      display: flex;
      flex: 0 0 auto;
      gap: 8px;
    }
    .nav-move-flow {
      display: flex;
      flex: 0 0 auto;
      gap: 0;
      margin-left: auto;
    }
    .nav .nav-button, .ops-link, .source-link {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 38px;
      padding: 8px 12px;
      border: 1px solid rgba(255, 255, 255, .2);
      border-radius: 6px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 800;
      white-space: nowrap;
    }
    .nav .nav-button.active {
      color: var(--navy);
      background: var(--lime);
      border-color: var(--lime);
    }
    .nav-flow-step {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 94px;
      min-height: 38px;
      margin-left: -1px;
      padding: 7px 18px 7px 21px;
      color: var(--white);
      background: var(--navy-2);
      border: 1px solid rgba(255, 255, 255, .24);
      border-radius: 5px;
      clip-path: polygon(0 0, calc(100% - 13px) 0, 100% 50%, calc(100% - 13px) 100%, 0 100%, 13px 50%);
      box-shadow: inset 0 0 0 1px rgba(255, 255, 255, .05);
      text-decoration: none;
      font-size: 12px;
      font-weight: 900;
      line-height: 1;
      white-space: nowrap;
      transition: transform .16s ease, background-color .16s ease, border-color .16s ease;
    }
    .nav-flow-step:first-child {
      margin-left: 0;
      clip-path: polygon(0 0, calc(100% - 13px) 0, 100% 50%, calc(100% - 13px) 100%, 0 100%);
    }
    .nav-flow-step.active {
      color: var(--navy);
      background: var(--lime);
      border-color: var(--lime);
    }
    .nav-flow-step:hover,
    .nav .nav-button:hover {
      transform: translateY(-1px);
    }
    .briefing {
      background: var(--navy);
      color: var(--white);
    }
    .main-briefing {
      position: relative;
      z-index: 3;
      overflow: visible;
      background: transparent;
      pointer-events: none;
    }
    .main-briefing::before {
      content: "";
      position: absolute;
      inset: 0;
      z-index: -1;
      background: linear-gradient(90deg, rgba(7, 21, 45, .97) 0%, rgba(7, 21, 45, .92) 42%, rgba(7, 21, 45, .56) 58%, rgba(7, 21, 45, 0) 76%);
      pointer-events: none;
    }
    .main-briefing .briefing-copy {
      pointer-events: auto;
    }
    .briefing-grid {
      display: grid;
      grid-template-columns: minmax(0, .48fr) minmax(0, .52fr);
      gap: 28px;
      align-items: stretch;
      padding: 38px 0 78px;
    }
    .briefing-copy,
    .briefing-grid > div:first-child {
      grid-column: 1;
    }
    .main-briefing .briefing-grid {
      grid-template-columns: minmax(0, 860px) minmax(0, 1fr);
      padding-bottom: 18px;
    }
    .section-label { color: var(--lime); margin: 0 0 8px; }
    h1, h2, h3, p { margin-top: 0; }
    h1 {
      margin-bottom: 14px;
      font-size: 34px;
      line-height: 1.18;
    }
    .move-title-destination {
      display: inline-block;
    }
    h2 {
      margin-bottom: 18px;
      font-size: 24px;
      line-height: 1.25;
    }
    h3 {
      margin-bottom: 8px;
      font-size: 17px;
      line-height: 1.35;
    }
    .lead {
      max-width: 780px;
      margin-bottom: 20px;
      color: #dce5f0;
      font-size: 16px;
    }
    .main-briefing .lead {
      max-width: 650px;
      margin-bottom: 0;
    }
    .status-line {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .status-pill, .tag {
      display: inline-flex;
      align-items: center;
      min-height: 28px;
      padding: 5px 10px;
      border-radius: 999px;
      background: rgba(255, 255, 255, .1);
      border: 1px solid rgba(255, 255, 255, .18);
      color: var(--white);
      font-size: 12px;
      font-weight: 800;
      white-space: nowrap;
    }
    .status-pill.lime, .tag.lime {
      color: var(--navy);
      background: var(--lime);
      border-color: var(--lime);
    }
    .ops-panel {
      background: var(--white);
      color: var(--ink);
      border: 1px solid rgba(255, 255, 255, .25);
      border-radius: 10px;
      overflow: hidden;
      box-shadow: var(--shadow);
    }
    .ops-panel-head {
      display: flex;
      justify-content: space-between;
      gap: 12px;
      padding: 14px 16px;
      color: var(--white);
      background: var(--navy-2);
    }
    .ops-panel-head strong { display: block; font-size: 15px; }
    .ops-panel-head span { color: #c9d3e1; font-size: 12px; }
    .metric-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      border-top: 1px solid var(--line);
    }
    .summary-above {
      margin-bottom: 22px;
    }
    .summary-above.compact {
      margin-bottom: 18px;
    }
    .summary-above .metric-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .summary-above .metric:nth-child(2n) {
      border-right: 0;
    }
    .summary-above .metric:nth-child(n+3) { border-bottom: 0; }
    .target-block {
      margin-bottom: 18px;
    }
    .target-block h2 {
      color: #ff0000;
      font-family: "Inter Variable", Arial, sans-serif;
      font-weight: 800;
      opacity: 1;
    }
    .target-block .info-card {
      min-height: 0;
    }
    .card-row.target-cards {
      display: block;
      grid-template-columns: none;
    }
    .target-cards .info-card {
      display: grid;
      grid-template-columns: 118px minmax(0, 1fr);
      gap: 14px;
      align-items: center;
      padding: 14px 16px;
    }
    .target-cards .info-card h3 {
      margin-bottom: 0;
    }
    .target-cards .info-card p {
      line-height: 1.65;
    }
    .card-row.mission-cards {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .metric {
      min-height: 92px;
      padding: 16px;
      border-right: 1px solid var(--line);
      border-bottom: 1px solid var(--line);
      background: var(--white);
    }
    .metric:nth-child(2n) { border-right: 0; }
    .metric strong {
      display: block;
      margin-top: 4px;
      color: var(--navy);
      font-size: 22px;
      line-height: 1.1;
    }
    .metric small { color: var(--muted); }
    section { padding: 34px 0; background: var(--white); }
    section.alt { background: var(--page); border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
    .dashboard-grid {
      display: grid;
      grid-template-columns: minmax(0, .94fr) minmax(360px, 1.06fr);
      gap: 22px;
      align-items: start;
    }
    .main-overview-section .dashboard-grid {
      --main-hero-pull: 299px;
      --main-info-left: max(18px, calc((100vw - 1180px) / 2));
      position: relative;
      display: block;
      width: 100%;
      max-width: none;
      margin: 0;
      padding-left: var(--main-info-left);
      min-height: 650px;
    }
    .overview-section {
      padding-top: 0;
      overflow: visible;
    }
    .main-overview-section {
      position: relative;
      padding-bottom: 0;
      overflow: visible;
      background: transparent;
      isolation: isolate;
    }
    .main-overview-section::before {
      content: "";
      position: absolute;
      top: calc(-1 * var(--main-hero-pull, 265px));
      right: 0;
      bottom: 0;
      left: 0;
      z-index: 1;
      background: linear-gradient(90deg, rgba(255,255,255,.98) 0%, rgba(255,255,255,.95) 38%, rgba(255,255,255,.72) 49%, rgba(255,255,255,.18) 62%, rgba(255,255,255,0) 78%);
      pointer-events: none;
    }
    .mission-stack {
      position: relative;
      z-index: 3;
    }
    .main-overview-section .mission-stack {
      width: min(1000px, calc(100vw - 36px), max(720px, calc(60vw - var(--main-info-left))));
      max-width: none;
    }
    .hero-overlap {
      position: relative;
      z-index: 2;
      margin-top: -370px;
    }
    .main-map-overlap {
      margin-top: -265px;
    }
    .hero-3d-overlap {
      margin-top: -265px;
    }
    .main-overview-section .hero-3d-overlap {
      position: absolute;
      top: calc(-1 * var(--main-hero-pull, 265px));
      right: 0;
      bottom: 0;
      z-index: 0;
      width: 60vw;
      min-height: 100%;
      margin-top: 0;
      justify-self: end;
      align-self: stretch;
    }
    .hero-3d-board {
      background: var(--navy);
      border: 1px solid rgba(255, 255, 255, .18);
      border-radius: 10px;
      overflow: hidden;
      box-shadow: var(--shadow);
    }
    .main-overview-section .hero-3d-board {
      border: 0;
      border-radius: 0;
      box-shadow: none;
    }
    .hero-3d-frame {
      display: block;
      width: 100%;
      height: clamp(340px, 42vw, 560px);
      border: 0;
      background: #dcecf2;
    }
    .main-overview-section .hero-3d-frame {
      position: absolute;
      inset: 0;
      height: 100%;
      min-height: 100%;
      pointer-events: none;
    }
    .strategy-map-overlap {
      margin-top: -303px;
    }
    .move-map-card.hero-overlap {
      margin-top: -370px;
    }
    .move-map-card.move-move-m01-map-overlap {
      margin-top: -409px;
    }
    .move-map-card.move-move-00-map-overlap {
      margin-top: -409px;
    }
    .move-map-card.move-move-03-map-overlap {
      margin-top: -383px;
    }
    .card-row {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
    }
    .info-card {
      background: var(--white);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
      box-shadow: 0 8px 18px rgba(7, 21, 45, .04);
    }
    .info-card.navy {
      color: var(--white);
      background: var(--navy);
      border-color: var(--navy);
    }
    .info-card.navy p { color: #d5dfeb; }
    .info-card.accent { border-left: 6px solid var(--lime); }
    .info-card p { margin-bottom: 0; color: #465367; }
    .map-board {
      background: var(--white);
      border: 1px solid var(--line);
      border-radius: 10px;
      overflow: hidden;
      box-shadow: var(--shadow);
    }
    .map-board img {
      display: block;
      width: 100%;
      height: auto;
      background: var(--soft);
    }
    .map-board .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      padding: 12px 14px;
      border-top: 1px solid var(--line);
      font-size: 12px;
      font-weight: 800;
      color: #344054;
    }
    .legend span { display: inline-flex; align-items: center; gap: 7px; }
    .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
    .dot.rider { background: var(--lime); }
    .dot.car { background: var(--navy); }
    .dot.walk { background: var(--amber); }
    .table-shell {
      background: var(--white);
      border: 1px solid var(--line);
      border-radius: 10px;
      overflow: hidden;
      box-shadow: var(--shadow);
    }
    .flat-table-section {
      position: relative;
      padding: 0 0 34px;
      background: var(--page);
    }
    .schedule-section::before {
      content: "";
      position: absolute;
      z-index: 0;
      top: 0;
      right: 0;
      left: 0;
      height: 66px;
      background: var(--navy);
    }
    .flat-table-section .wrap {
      width: min(100%, 1180px);
    }
    .schedule-map-grid {
      position: relative;
      z-index: 1;
      display: grid;
      grid-template-columns: minmax(0, .55fr) minmax(360px, .45fr);
      gap: 18px;
      align-items: start;
    }
    .schedule-map-board {
      z-index: 2;
      margin-top: 33px;
      position: sticky;
      top: 92px;
    }
    .schedule-map-board img {
      aspect-ratio: auto;
      object-fit: contain;
      object-position: center;
    }
    .flat-table-shell {
      border: 0;
      border-radius: 0;
      box-shadow: none;
      background: transparent;
      overflow: visible;
    }
    .flat-table-shell .table-head {
      position: relative;
      z-index: 1;
      border-radius: 0;
      box-shadow: none;
      clip-path: none;
    }
    .schedule-section .flat-table-shell .table-head {
      box-shadow: 0 0 0 100vmax var(--navy);
      clip-path: inset(0 -100vmax);
    }
    .flat-table-shell thead {
      box-shadow: 0 0 0 100vmax var(--navy-3);
      clip-path: inset(0 -100vmax);
    }
    .flat-table-shell thead tr {
      box-shadow: 0 0 0 100vmax var(--navy-3);
      clip-path: inset(0 -100vmax);
    }
    .table-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 16px 18px;
      color: var(--white);
      background: var(--navy);
    }
    .table-head h2 { margin-bottom: 0; color: var(--white); }
    .table-caption { color: #c7d2e2; }
    table { width: 100%; border-collapse: collapse; background: var(--white); }
    .ops-schedule-shell table {
      min-width: 0;
      table-layout: fixed;
    }
    th, td {
      padding: 13px 14px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
    }
    th {
      color: var(--white);
      background: var(--navy-3);
      font-size: 12px;
      font-weight: 900;
    }
    td { color: #273244; }
    td {
      overflow-wrap: anywhere;
      line-break: strict;
    }
    tr:last-child td { border-bottom: 0; }
    .ops-schedule-shell th:nth-child(1) { width: 78px; }
    .ops-schedule-shell th:nth-child(2) { width: 74px; }
    .ops-schedule-shell th:nth-child(3) { width: 92px; }
    .ops-schedule-shell th:nth-child(4) { width: 142px; }
    .ops-schedule-shell th:nth-child(5) { width: 96px; }
    .ops-schedule-shell [data-label='Time'] { width: 74px; }
    .ops-schedule-shell [data-label='Phase'] { width: 92px; }
    .ops-schedule-shell [data-label='Team Position'] { width: 142px; }
    .ops-schedule-shell [data-label='Course Point'] { width: 96px; }
    .ops-schedule-shell {
      overflow-x: auto;
    }
    .ops-schedule-shell .date-cell {
      width: 82px;
      padding: 13px 10px;
      border-right: 1px solid var(--line);
      background: var(--white);
      vertical-align: top;
    }
    .ops-schedule-shell .date-cell span,
    .schedule-date {
      display: inline-block;
      width: auto;
      min-height: 0;
      padding: 0;
      border-radius: 0;
      color: var(--navy);
      background: transparent;
      font-size: 12px;
      font-weight: 900;
      line-height: 1.1;
      white-space: nowrap;
    }
    .ops-schedule-shell .phase-cell {
      position: relative;
      padding-left: 14px;
      white-space: nowrap;
    }
    .phase {
      display: inline-flex;
      align-items: center;
      min-width: 74px;
      justify-content: center;
      padding: 5px 8px;
      border-radius: 6px;
      color: var(--white);
      background: var(--navy);
      font-size: 12px;
      font-weight: 900;
    }
    .phase.sp { color: var(--lime); background: var(--navy-3); }
    .gate {
      border-left: 4px solid var(--lime);
      padding-left: 10px;
      font-weight: 700;
    }
    .reveal {
      opacity: 0;
      transform: translateY(16px);
      transition: opacity .58s ease, transform .58s ease;
      will-change: opacity, transform;
    }
    .reveal.is-visible {
      opacity: 1;
      transform: translateY(0);
    }
    .main-overview-section .hero-3d-board.reveal {
      transform: none;
      transition: opacity .72s ease;
    }
    .main-overview-section .hero-3d-board.reveal.is-visible {
      transform: none;
    }
    .main-briefing .briefing-copy.reveal {
      opacity: 1;
      transform: none;
    }
    .decision-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 14px;
    }
    .decision {
      background: var(--white);
      border: 1px solid var(--line);
      border-top: 6px solid var(--navy);
      border-radius: 8px;
      padding: 16px;
    }
    .decision strong {
      display: block;
      margin-bottom: 8px;
      color: var(--navy);
      font-size: 22px;
    }
    .gantt-section {
      margin-top: 28px;
      background:
        linear-gradient(180deg, rgba(255,255,255,.72), rgba(246,250,253,.92) 18%, #edf5fb 100%);
      border-top: 1px solid #d6e5f0;
      border-bottom: 1px solid #d6e5f0;
      box-shadow: inset 0 1px 0 rgba(255,255,255,.86);
    }
    .gantt-head {
      display: flex;
      align-items: end;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 18px;
    }
    .gantt-head h2 { margin: 0; }
    .gantt-head span {
      color: var(--muted);
      font-size: 13px;
      font-weight: 800;
    }
    .ops-gantt {
      background: #f7fbfe;
      border: 1px solid #cbddec;
      box-shadow: 0 16px 42px rgba(7,21,45,.08);
      overflow: hidden;
    }
    .gantt-title-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 16px 20px;
      background: #0f3154;
      color: var(--white);
      border-bottom: 3px solid rgba(126, 207, 47, .86);
    }
    .gantt-title-bar strong {
      font-size: 20px;
      line-height: 1.25;
    }
    .gantt-title-bar span {
      color: #d6e4f1;
      font-size: 12px;
      font-weight: 800;
      text-align: right;
    }
    .gantt-axis {
      display: grid;
      grid-template-columns: repeat(8, minmax(0, 1fr));
      background: #193d63;
      color: #dbe8f4;
      font-size: 11px;
      font-weight: 900;
      letter-spacing: .04em;
      text-transform: uppercase;
      border-bottom: 1px solid rgba(255,255,255,.12);
    }
    .gantt-axis span {
      padding: 9px 10px;
      border-right: 1px solid rgba(255,255,255,.12);
    }
    .gantt-scroll {
      overflow-x: auto;
      background:
        linear-gradient(180deg, rgba(255,255,255,.98), rgba(243,249,253,.98));
    }
    .gantt-inner {
      position: relative;
      min-width: 920px;
      padding: 28px 20px 24px;
    }
    .gantt-track {
      position: relative;
      height: 132px;
      border-left: 1px solid #d6e2ed;
      border-right: 1px solid #d6e2ed;
      background:
        repeating-linear-gradient(90deg, rgba(12,47,82,.045) 0 1px, transparent 1px 12.5%),
        linear-gradient(180deg, rgba(255,255,255,.92), rgba(235,244,251,.78));
    }
    .gantt-main-line {
      position: absolute;
      left: 0;
      right: 0;
      top: 66px;
      height: 3px;
      background: rgba(84, 116, 145, .55);
    }
    .gantt-bar {
      position: absolute;
      left: var(--left);
      top: 43px;
      width: var(--width);
      min-width: 48px;
      min-height: 44px;
      padding: 8px 10px;
      border-radius: 7px;
      color: #edf6ff;
      background: linear-gradient(135deg, #193d63, #102d4d);
      border: 1px solid rgba(213,230,244,.16);
      box-shadow: 0 10px 22px rgba(7,21,45,.12);
      font-size: 12px;
      font-weight: 900;
      line-height: 1.25;
      display: grid;
      align-content: center;
      z-index: 3;
    }
    .gantt-bar.sp {
      color: #c8ff55;
      background: #183153;
      border: 1px solid rgba(169,255,10,.38);
    }
    .gantt-bar small {
      color: #dbe8f4;
      display: block;
      font-size: 10px;
      font-weight: 800;
      margin-top: 3px;
    }
    .gantt-bar.sp small { color: rgba(255,255,255,.78); }
    .gantt-gate {
      position: absolute;
      left: var(--left);
      top: 0;
      bottom: 0;
      width: 2px;
      background: linear-gradient(180deg, rgba(57, 98, 129, .14), rgba(57, 98, 129, .38));
      z-index: 1;
    }
    .gantt-gate::before {
      content: attr(data-time);
      position: absolute;
      left: 50%;
      top: 6px;
      transform: translate(-50%, -100%);
      padding: 5px 9px;
      border-radius: 999px;
      background: #e9f3fb;
      color: #123050;
      border: 1px solid rgba(37, 78, 111, .2);
      font-size: 11px;
      font-weight: 950;
      white-space: nowrap;
      box-shadow: 0 6px 14px rgba(7,21,45,.08);
    }
    .gantt-gate::after {
      content: "";
      position: absolute;
      left: 50%;
      bottom: 2px;
      transform: translateX(-50%);
      border-left: 6px solid transparent;
      border-right: 6px solid transparent;
      border-top: 8px solid rgba(57, 98, 129, .5);
    }
    .gantt-branches {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 16px;
      margin-top: 22px;
      position: relative;
      z-index: 2;
    }
    .gantt-branch {
      background: linear-gradient(180deg, #fff, #f9fcff);
      border: 1px solid #cbddec;
      border-top: 4px solid #102d4d;
      border-left: 4px solid rgba(142, 224, 57, .72);
      border-radius: 8px;
      padding: 14px 14px 15px;
      box-shadow: 0 12px 24px rgba(7,21,45,.07);
    }
    .gantt-branch strong {
      display: block;
      color: #10233d;
      font-size: 17px;
      margin-bottom: 6px;
    }
    .gantt-branch span {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      color: #415d77;
      font-size: 12px;
      font-weight: 900;
      margin-bottom: 8px;
    }
    .gantt-branch p {
      margin: 0;
      color: #1d3348;
      font-weight: 700;
      line-height: 1.75;
    }
    .gantt-note {
      margin-top: 14px;
      color: #526d84;
      font-size: 12px;
      font-weight: 800;
    }
    .protocol {
      display: grid;
      grid-template-columns: minmax(0, .95fr) minmax(0, 1.05fr);
      gap: 18px;
      align-items: stretch;
    }
    .protocol-list {
      margin: 0;
      padding-left: 20px;
      color: #344054;
    }
    .protocol-list li { margin: 6px 0; }
    .format-panel {
      display: grid;
      align-content: start;
      gap: 8px;
    }
    .format-heading {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      width: fit-content;
      color: var(--navy);
      text-decoration: none;
      font-size: 13px;
      font-weight: 900;
    }
    .format-heading:hover {
      text-decoration: underline;
    }
    .discord-icon {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 28px;
      height: 28px;
      border-radius: 8px;
      color: var(--white);
      background: var(--discord);
    }
    .discord-icon svg {
      display: block;
      width: 18px;
      height: 18px;
    }
    .discord-wordmark {
      color: var(--discord);
      font-size: 18px;
      font-weight: 950;
      line-height: 1;
      letter-spacing: 0;
    }
    .format-heading-text {
      color: var(--navy);
      font-size: 13px;
      font-weight: 900;
    }
    .format-box {
      position: relative;
      padding: 18px;
      color: var(--white);
      background: var(--navy);
      border-radius: 8px;
      border-left: 8px solid var(--discord);
      font-family: Consolas, "Yu Gothic", Meiryo, monospace;
      font-size: 13px;
    }
    .format-copy {
      position: absolute;
      top: 2px;
      right: 0;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 32px;
      height: 32px;
      min-height: 32px;
      padding: 0;
      border: 0;
      border-radius: 6px;
      color: #c8d0dc;
      background: rgba(255, 255, 255, .045);
      font-size: 0;
      cursor: pointer;
      box-shadow: none;
    }
    .format-copy:hover {
      color: #eef2f7;
      background: rgba(255, 255, 255, .10);
    }
    .format-copy:focus-visible {
      outline: 2px solid #d1d5db;
      outline-offset: 2px;
    }
    .format-copy::before,
    .format-copy::after {
      content: "";
      position: absolute;
      width: 12px;
      height: 14px;
      border: 2px solid currentColor;
      border-radius: 3px;
      box-sizing: border-box;
    }
    .format-copy::before {
      transform: translate(-3px, 3px);
      opacity: .72;
    }
    .format-copy::after {
      transform: translate(3px, -3px);
      background: var(--navy);
    }
    .format-copy.is-copied {
      color: #e5e7eb;
      background: rgba(255, 255, 255, .12);
    }
    .format-copy.is-copied::before {
      width: 14px;
      height: 8px;
      border: 0;
      border-left: 2px solid currentColor;
      border-bottom: 2px solid currentColor;
      border-radius: 0;
      transform: rotate(-45deg);
      opacity: 1;
    }
    .format-copy.is-copied::after {
      display: none;
    }
    .format-sample {
      position: relative;
      padding: 0 46px 12px 0;
      margin: 0 0 12px;
      border-bottom: 1px solid rgba(255, 255, 255, .16);
      line-height: 1.65;
    }
    .format-sample:last-child {
      padding-bottom: 0;
      margin-bottom: 0;
      border-bottom: 0;
    }
    .format-time {
      display: block;
      color: var(--lime);
      font-weight: 900;
    }
    .link-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
    }
    .flow-nav {
      display: grid;
      grid-template-columns: repeat(7, minmax(128px, 1fr));
      gap: 0;
      align-items: stretch;
    }
    .flow-step {
      position: relative;
      min-height: 82px;
      margin-right: -18px;
      padding: 13px 30px 13px 18px;
      color: var(--white);
      background: var(--navy);
      border: 1px solid rgba(255, 255, 255, .45);
      clip-path: polygon(0 0, calc(100% - 24px) 0, 100% 50%, calc(100% - 24px) 100%, 0 100%, 24px 50%);
      text-decoration: none;
      box-shadow: 0 8px 18px rgba(7, 21, 45, .06);
    }
    .flow-step:first-child {
      clip-path: polygon(0 0, calc(100% - 24px) 0, 100% 50%, calc(100% - 24px) 100%, 0 100%);
    }
    .flow-step:last-child {
      margin-right: 0;
    }
    .flow-step.primary {
      color: var(--navy);
      background: var(--lime);
      border-color: var(--lime);
    }
    .flow-step strong {
      display: block;
      font-size: 13px;
      line-height: 1.2;
    }
    .flow-step span {
      display: block;
      margin-top: 6px;
      color: rgba(255, 255, 255, .78);
      font-size: 11px;
      font-weight: 800;
      line-height: 1.45;
    }
    .flow-step.primary span {
      color: rgba(7, 21, 45, .72);
    }
    .flow-step:hover {
      transform: translateY(-1px);
      text-decoration: none;
    }
    .ops-link {
      min-height: 58px;
      justify-content: flex-start;
      color: var(--navy);
      background: var(--white);
      border-color: var(--line);
      box-shadow: 0 8px 18px rgba(7, 21, 45, .04);
    }
    .ops-link strong { display: block; }
    .ops-link span { display: block; color: var(--muted); font-size: 12px; font-weight: 700; }
    .ops-link.primary {
      color: var(--navy);
      background: var(--lime);
      border-color: var(--lime);
    }
    .sources {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .source-groups {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    .source-group {
      padding: 14px;
      background: var(--white);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: 0 8px 18px rgba(7, 21, 45, .04);
    }
    .source-group h3 {
      margin-bottom: 10px;
      color: var(--navy);
      font-size: 14px;
    }
    .source-group .sources {
      gap: 8px;
    }
    .source-link {
      color: var(--navy);
      background: var(--white);
      border-color: var(--line);
    }
    .page-briefing {
      padding: 0;
    }
    .page-briefing .briefing-grid {
      padding-bottom: 38px;
    }
    .page-briefing .lead {
      max-width: 900px;
    }
    .move-briefing .briefing-grid {
      min-height: 370px;
    }
    .section-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 18px;
    }
    .summary-table td:first-child {
      width: 180px;
      color: var(--navy);
      font-weight: 900;
      background: #f7fafc;
    }
    .strategy-grid {
      display: grid;
      grid-template-columns: minmax(0, .94fr) minmax(360px, 1.06fr);
      gap: 22px;
      align-items: start;
    }
    .phase-map-card {
      background: var(--white);
      border: 1px solid var(--line);
      border-radius: 10px;
      overflow: hidden;
      box-shadow: var(--shadow);
    }
    .phase-map-card img {
      display: block;
      width: 100%;
      height: auto;
      background: var(--soft);
    }
    .phase-map-body {
      padding: 16px;
      border-top: 1px solid var(--line);
    }
    .phase-map-body p {
      color: #465367;
      margin-bottom: 12px;
    }
    .map-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 12px;
    }
    .map-button {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 38px;
      padding: 8px 12px;
      border-radius: 6px;
      color: var(--navy);
      background: var(--lime);
      border: 1px solid var(--lime);
      text-decoration: none;
      font-size: 13px;
      font-weight: 900;
    }
    .gmaps-details {
      margin-top: 12px;
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      background: #f7fafc;
    }
    .gmaps-details summary {
      cursor: pointer;
      padding: 10px 12px;
      color: var(--navy);
      font-size: 13px;
      font-weight: 900;
    }
    .map-frame {
      display: block;
      width: 100%;
      height: 320px;
      border: 0;
      background: var(--soft);
    }
    .adopted-animation {
      padding: 0;
      background: var(--white);
      border-top: 1px solid var(--line);
      border-bottom: 1px solid var(--line);
    }
    .adopted-animation .wrap {
      width: 100%;
      max-width: none;
      padding: 0;
    }
    .animation-shell {
      position: relative;
      border: 0;
      border-radius: 0;
      overflow: hidden;
      background: var(--navy);
      box-shadow: none;
    }
    .animation-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 16px 18px;
      color: var(--white);
      background: var(--navy);
      border-bottom: 4px solid var(--lime);
    }
    .animation-head h2 {
      margin: 0;
      color: var(--white);
    }
    .animation-head span {
      color: #c7d2e2;
      font-size: 12px;
      font-weight: 800;
    }
    .animation-frame {
      display: block;
      width: 100%;
      height: min(78vh, 740px);
      min-height: 560px;
      border: 0;
      background: #dcecf2;
    }
    .animation-interaction-lock {
      position: absolute;
      left: 0;
      right: 0;
      top: 64px;
      bottom: clamp(160px, 22vh, 230px);
      z-index: 8;
      background: transparent;
      cursor: default;
      touch-action: pan-y;
    }
    .animation-shell:fullscreen .animation-interaction-lock,
    .animation-shell:-webkit-full-screen .animation-interaction-lock {
      display: none;
    }
    .note-list {
      margin: 0;
      padding-left: 20px;
      color: #344054;
    }
    .note-list li {
      margin: 8px 0;
    }
    .reg-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    .reg-card {
      background: var(--white);
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      box-shadow: 0 8px 18px rgba(7, 21, 45, .04);
    }
    .reg-head {
      padding: 12px 14px;
      color: var(--white);
      background: var(--navy);
    }
    .reg-head small {
      display: block;
      color: var(--lime);
      font-weight: 900;
    }
    .reg-head h3 {
      margin: 2px 0 0;
      font-size: 15px;
    }
    .reg-card p {
      margin: 0;
      padding: 12px 14px;
      color: #465367;
    }
    .reg-image-frame {
      max-height: 300px;
      overflow: auto;
      border-top: 1px solid var(--line);
      border-bottom: 1px solid var(--line);
      background: #f7fafc;
    }
    .reg-image-button {
      display: block;
      width: 100%;
      padding: 0;
      border: 0;
      background: transparent;
      cursor: zoom-in;
      text-align: left;
    }
    .reg-image-button:focus-visible {
      outline: 3px solid var(--lime);
      outline-offset: -3px;
    }
    .reg-image-frame img {
      display: block;
      width: 100%;
      height: auto;
    }
    .map-lightbox {
      position: fixed;
      inset: 0;
      z-index: 3000;
      display: none;
      padding: 20px;
      background: rgba(7, 21, 45, .92);
    }
    .map-lightbox.open {
      display: flex;
      align-items: stretch;
      justify-content: center;
    }
    .map-lightbox-panel {
      display: flex;
      flex-direction: column;
      width: min(100%, 1280px);
      min-height: 0;
      border: 1px solid rgba(255, 255, 255, .18);
      border-radius: 10px;
      overflow: hidden;
      background: var(--white);
      box-shadow: 0 24px 70px rgba(0, 0, 0, .45);
    }
    .map-lightbox-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      padding: 12px 14px;
      color: var(--white);
      background: var(--navy);
    }
    .map-lightbox-title {
      margin: 0;
      font-weight: 900;
      line-height: 1.35;
    }
    .map-lightbox-close {
      min-width: 42px;
      min-height: 36px;
      border: 1px solid rgba(255, 255, 255, .3);
      border-radius: 6px;
      color: var(--navy);
      background: var(--lime);
      font-size: 20px;
      font-weight: 900;
      cursor: pointer;
    }
    .map-lightbox-body {
      min-height: 0;
      overflow: auto;
      background: #f7fafc;
      touch-action: pan-x pan-y pinch-zoom;
    }
    .map-lightbox-body img {
      display: block;
      width: min(100%, 1180px);
      height: auto;
      margin: 0 auto;
    }
    .reg-links {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding: 12px 14px;
    }
    .supply-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
    }
    .supply-grid a {
      display: block;
      padding: 14px;
      color: var(--navy);
      background: var(--white);
      border: 1px solid var(--line);
      border-left: 5px solid var(--lime);
      border-radius: 8px;
      text-decoration: none;
      font-weight: 900;
    }
    .move-pager {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 18px;
    }
    .move-pager .source-link.active {
      background: var(--lime);
      border-color: var(--lime);
    }
    .footer {
      padding: 22px 0 82px;
      color: #c6d0df;
      background: var(--navy);
      border-top: 4px solid var(--lime);
      font-size: 12px;
    }
    .bottom-nav {
      position: fixed;
      left: 0;
      right: 0;
      bottom: 0;
      z-index: 22;
      display: none;
      gap: 8px;
      overflow-x: auto;
      padding: 9px 12px;
      background: rgba(7, 21, 45, .96);
      border-top: 3px solid var(--lime);
    }
    .bottom-nav a {
      flex: 0 0 auto;
      min-height: 38px;
      padding: 8px 11px;
      border-radius: 6px;
      color: var(--white);
      text-decoration: none;
      font-size: 12px;
      font-weight: 900;
      border: 1px solid rgba(255, 255, 255, .18);
    }
    .bottom-nav a.active { color: var(--navy); background: var(--lime); border-color: var(--lime); }
    @media (max-width: 940px) {
      .topbar-inner { align-items: flex-start; flex-direction: column; gap: 10px; }
      .brand { min-width: 0; }
      .nav { width: 100%; justify-content: flex-start; flex: 0 0 auto; }
      .nav-move-flow { margin-left: auto; }
      .briefing-grid, .dashboard-grid, .protocol, .strategy-grid, .schedule-map-grid { grid-template-columns: 1fr; }
      .main-overview-section .dashboard-grid {
        width: 100%;
        margin: 0;
        padding-left: 0;
        min-height: 0;
        grid-template-columns: 1fr;
      }
      .main-briefing {
        background: var(--navy);
      }
      .main-briefing::before,
      .main-overview-section::before {
        display: none;
      }
      .main-overview-section {
        padding-bottom: 34px;
        background: transparent;
      }
      .main-overview-section .mission-stack {
        width: 100%;
        padding: 0 18px;
      }
      .briefing-grid { padding-bottom: 34px; }
      .main-briefing .briefing-grid { padding-bottom: 22px; }
      .hero-overlap { margin-top: 0; }
      .hero-3d-overlap,
      .main-overview-section .hero-3d-overlap {
        position: absolute;
        top: 0;
        right: 0;
        bottom: 0;
        left: 0;
        z-index: 0;
        width: 100%;
        min-height: 100%;
        opacity: .7;
        pointer-events: none;
      }
      .main-overview-section .hero-3d-board {
        border: 0;
        border-radius: 0;
        box-shadow: var(--shadow);
      }
      .main-overview-section .hero-3d-frame {
        position: absolute;
        inset: 0;
        height: 100%;
        min-height: 100%;
      }
      .schedule-map-board { position: static; margin-top: 18px; }
      .move-briefing .briefing-grid { min-height: 0; }
      .card-row, .mission-cards, .decision-grid, .link-grid, .reg-grid, .supply-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .flow-nav {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
      }
      .flow-step,
      .flow-step:first-child {
        margin-right: 0;
        padding: 14px 18px;
        clip-path: polygon(0 0, calc(100% - 22px) 0, 100% 50%, calc(100% - 22px) 100%, 0 100%);
      }
    }
    @media (min-width: 941px) and (max-width: 1200px) {
      .move-map-card.move-move-m01-map-overlap {
        margin-top: -435px;
      }
      .move-map-card.move-move-00-map-overlap {
        margin-top: -449px;
      }
    }
    @media (max-width: 640px) {
      body { font-size: 14px; }
      .wrap { width: min(100% - 24px, 1180px); }
      .briefing-grid { padding: 24px 0; }
      .main-briefing .briefing-grid { padding: 20px 0 18px; }
      h1 { font-size: 26px; }
      h2 { font-size: 21px; }
      .metric-grid, .card-row, .target-cards, .mission-cards, .decision-grid, .link-grid, .reg-grid, .supply-grid, .source-groups { grid-template-columns: 1fr; }
      .flow-nav { grid-template-columns: 1fr; }
      .target-cards .info-card { grid-template-columns: 1fr; align-items: start; }
      .target-cards .info-card h3 { margin-bottom: 6px; }
      .summary-above .metric-grid { grid-template-columns: 1fr; }
      .summary-above .metric { border-right: 0; border-bottom: 1px solid var(--line); }
      .summary-above .metric:last-child { border-bottom: 0; }
      .topbar { position: static; }
      .nav { display: none; }
      .bottom-nav { display: flex; }
      .map-lightbox { padding: 8px; }
      .map-lightbox-panel { border-radius: 8px; }
      .map-lightbox-head { padding: 10px 12px; }
      .map-lightbox-body img { width: 100%; }
      .table-head { align-items: flex-start; flex-direction: column; }
      .gantt-head,
      .gantt-title-bar {
        align-items: flex-start;
        flex-direction: column;
      }
      .gantt-head span,
      .gantt-title-bar span { text-align: left; }
      .gantt-inner {
        min-width: 760px;
        padding: 24px 14px 18px;
      }
      .gantt-branches { gap: 10px; }
      .gantt-branch {
        padding: 12px;
        font-size: 12px;
      }
      .gantt-bar { font-size: 11px; }
      .ops-schedule-shell table {
        width: 100%;
        margin-left: 0;
        min-width: 0;
      }
      table, thead, tbody, tr, th, td { display: block; }
      thead { display: none; }
      tr { border-bottom: 1px solid var(--line); padding: 10px 12px; }
      tr:last-child { border-bottom: 0; }
      td {
        border-bottom: 0;
        padding: 5px 0;
      }
      .ops-schedule-shell .phase-cell {
        border-left: 0;
        padding-left: 0;
      }
      .ops-schedule-shell .date-cell {
        width: auto;
        border-right: 0;
        border-bottom: 1px solid var(--line);
        padding: 8px 0 6px;
        background: transparent;
      }
      .schedule-date {
        position: static;
        transform: none;
        width: auto;
        min-height: 24px;
        margin: 0 0 4px;
        padding: 4px 8px;
      }
      td::before {
        content: attr(data-label);
        display: block;
        color: var(--muted);
        font-size: 11px;
        font-weight: 900;
      }
      .phase { min-width: 64px; }
    }
    @media (prefers-reduced-motion: reduce) {
      .reveal {
        opacity: 1;
        transform: none;
        transition: none;
      }
      .nav-flow-step,
      .nav .nav-button,
      .flow-step {
        transition: none;
      }
    }
    @media print {
      .topbar, .bottom-nav { display: none; }
      body { background: var(--white); }
      section, .briefing { break-inside: avoid; }
      .footer { padding-bottom: 22px; }
    }
    """


def a(href: str, label: str, cls: str = "ops-link") -> str:
    return f'<a class="{cls}" href="{escape(href, quote=True)}">{label}</a>'


def external_link(href: str, label: str) -> str:
    return (
        f'<a class="source-link" href="{escape(href, quote=True)}" '
        f'target="_blank" rel="noopener">{escape(label)}</a>'
    )


def schedule_rows() -> str:
    rows = [
        {
            "phase": "Move -01",
            "kind": "move",
            "time": "6/13 20:26-21:10",
            "team": "原ノ町駅 → ギークハウス小高",
            "point": "前泊・車両回収",
            "action": "ひたち21号で原ノ町20:26着。20:30-20:45で4名合流、社用車回収、燃料・荷室・翌朝準備を確認し、21:10までにギークハウス小高へ入る。",
            "gate": "21:10までに到着できない場合は、給油・代替車・タクシー等をその場で判断。",
        },
        {
            "phase": "Move 00",
            "kind": "move",
            "time": "6/14 03:10-04:40",
            "team": "ギークハウス小高 → 天神岬スポーツ公園",
            "point": "会場入り・補給購入",
            "action": "03:10出発。小高、浪江、国道6号沿いの営業中コンビニで短時間の買い出しを行い、04:40からSP0準備に入る。",
            "gate": "04:20までに会場周辺へ近づけない場合、買い出しを打ち切りSP0準備を優先。",
        },
        {
            "phase": "SP0",
            "kind": "sp",
            "time": "6/14 04:40-04:55",
            "team": "天神岬スポーツ公園周辺",
            "point": "Start",
            "action": "出走前にパイロット 荒川景へ声掛け。服装、位置、コンディションを確認。",
            "gate": "05:05までに楢葉側を離脱できない場合、SP1を見送る。",
        },
        {
            "phase": "Move 01",
            "kind": "move",
            "time": "6/14 04:55-05:58",
            "team": "楢葉スタートエリア → 富岡",
            "point": "SP1へ先回り",
            "action": "楢葉側を早めに離脱し、規制外道路から富岡方面へ移動。会場深部へ車を入れすぎない。",
            "gate": "富岡到着後は駐車・徒歩導線を優先し、観戦位置を欲張らない。",
        },
        {
            "phase": "SP1",
            "kind": "sp",
            "time": "6/14 05:58-06:02",
            "team": "富岡総合スポーツセンター付近",
            "point": "11km",
            "action": "パイロットをランデブーしたら速やかに撤収。撮影より離脱を優先。",
            "gate": "06:05までに離脱できない場合、SP2を見送る。",
        },
        {
            "phase": "Move 02",
            "kind": "move",
            "time": "6/14 06:02-06:58",
            "team": "富岡 → 南相馬市馬事公苑",
            "point": "SP2へ常磐道優先",
            "action": "常磐道を優先し、コース近接道路や規制区間を避けて南相馬IC側から接近。",
            "gate": "伝承館追加は行わない。SP2到着余白を最優先。",
        },
        {
            "phase": "SP2",
            "kind": "sp",
            "time": "6/14 06:58-07:08",
            "team": "南相馬市馬事公苑付近",
            "point": "57km",
            "action": "南相馬IC側から規制外で接近。ランデブー後は山側へ向かわず楢葉へ戻る。",
            "gate": "07:12までに撤収できない場合、葛尾・都路方面へは向かわない。",
        },
        {
            "phase": "Move 03",
            "kind": "move",
            "time": "6/14 07:08-08:45",
            "team": "南相馬市馬事公苑 → 楢葉終盤",
            "point": "SP3へ常磐道南下",
            "action": "南相馬IC側から常磐道南下を優先。08:20を目安に楢葉側で車移動を終了。",
            "gate": "08:20までに戻れない場合はフィニッシュ観戦を捨てる。",
        },
        {
            "phase": "SP3",
            "kind": "sp",
            "time": "6/14 08:45-08:55",
            "team": "楢葉終盤またはフィニッシュ付近",
            "point": "終盤",
            "action": "車移動を終え、徒歩で終盤を観戦。フィニッシュは現地誘導と徒歩時間に余裕がある場合のみ。",
            "gate": "車で追いかけず、徒歩観戦へ切り替える。",
        },
    ]
    date_labels = []
    for row in rows:
        raw_time = str(row["time"])
        date_part = raw_time.split(" ", 1)[0] if " " in raw_time else ""
        date_labels.append("6/13 夜" if date_part == "6/13" else date_part)
    date_counts: dict[str, int] = {}
    for label in date_labels:
        if label:
            date_counts[label] = date_counts.get(label, 0) + 1

    html_rows = []
    emitted_dates: set[str] = set()
    for row in rows:
        phase_class = "phase sp" if row["kind"] == "sp" else "phase"
        raw_time = str(row["time"])
        if " " in raw_time:
            date_part, time_part = raw_time.split(" ", 1)
        else:
            date_part, time_part = "", raw_time
        date_label = "6/13 夜" if date_part == "6/13" else date_part
        date_cell = ""
        if date_label and date_label not in emitted_dates:
            emitted_dates.add(date_label)
            date_cell = (
                f"<td class='date-cell' rowspan='{date_counts[date_label]}' data-label='Date'>"
                f"<span>{escape(date_label)}</span></td>"
            )
        html_rows.append(
            "<tr>"
            f"{date_cell}"
            f"<td data-label='Time'>{escape(time_part)}</td>"
            f"<td class='phase-cell' data-label='Phase'><span class='{phase_class}'>{escape(row['phase'])}</span></td>"
            f"<td data-label='Team Position'>{escape(row['team'])}</td>"
            f"<td data-label='Course Point'>{escape(row['point'])}</td>"
            f"<td data-label='Action'>{escape(row['action'])}</td>"
            "</tr>"
        )
    return "\n".join(html_rows)


def decision_gantt() -> str:
    bars = [
        ("Move 00", "03:10-04:40", "move", 2.0, 12.0),
        ("SP0", "04:40-04:55", "sp", 16.0, 8.0),
        ("Move 01", "04:55-05:58", "move", 27.0, 12.0),
        ("SP1", "05:58-06:02", "sp", 42.0, 8.0),
        ("Move 02", "06:02-06:58", "move", 53.0, 12.0),
        ("SP2", "06:58-07:08", "sp", 68.0, 8.0),
        ("Move 03", "07:08-08:45", "move", 79.0, 12.0),
        ("SP3", "08:45-08:55", "sp", 93.0, 6.0),
    ]
    gates = [
        ("05:05", 25.0),
        ("06:05", 51.0),
        ("07:12", 77.0),
        ("08:20", 88.0),
    ]
    branches = [
        ("05:05", "SP1見送り", "楢葉側を離脱できない場合、富岡へ追わず次の成立性を優先する。"),
        ("06:05", "SP2見送り", "富岡を離脱できない場合、南相馬へ追わず楢葉帰還準備に切り替える。"),
        ("07:12", "楢葉直行", "馬事公苑で撤収できない場合、葛尾・都路方面へは向かわず楢葉へ戻る。"),
        ("08:20", "フィニッシュ見送り", "楢葉側へ戻れない場合、終盤観戦を捨てて安全に見える地点へ変更する。"),
    ]

    bars_html = "\n".join(
        (
            f'<span class="gantt-bar {kind}" style="--left:{left:.1f}%; --width:{width:.1f}%;">'
            f"{escape(label)}<small>{escape(time)}</small></span>"
        )
        for label, time, kind, left, width in bars
    )
    gates_html = "\n".join(
        f'<span class="gantt-gate" style="--left:{left:.1f}%;" data-time="{escape(time, quote=True)}"></span>'
        for time, left in gates
    )
    branches_html = "\n".join(
        (
            "<article class='gantt-branch'>"
            f"<strong>{escape(time)}</strong>"
            f"<span>↳ {escape(plan)}</span>"
            f"<p>{escape(text)}</p>"
            "</article>"
        )
        for time, plan, text in branches
    )
    return f"""
      <div class="ops-gantt reveal">
        <div class="gantt-title-bar">
          <strong>Decision Gates / Gantt</strong>
          <span>6/14 Race Operation / Ordered main line and branch plan</span>
        </div>
        <div class="gantt-axis" aria-hidden="true">
          <span>Move 00</span><span>SP0</span><span>Move 01</span><span>SP1</span><span>Move 02</span><span>SP2</span><span>Move 03</span><span>SP3</span>
        </div>
        <div class="gantt-scroll">
          <div class="gantt-inner">
            <div class="gantt-track" aria-label="6月14日の主線スケジュールと判断ゲート">
              <span class="gantt-main-line"></span>
              {bars_html}
              {gates_html}
            </div>
            <div class="gantt-branches">
              {branches_html}
            </div>
            <p class="gantt-note">判断時刻を越えた地点は追わず、主線から分岐計画へ即時切り替える。</p>
          </div>
        </div>
      </div>
    """


def decision_cards() -> str:
    decisions = [
        ("05:05", "楢葉側を離脱できない場合、SP1を見送る。"),
        ("06:05", "富岡を離脱できない場合、SP2を見送る。"),
        ("07:12", "馬事公苑で撤収できない場合、葛尾・都路方面へは向かわない。"),
        ("08:20", "楢葉側へ戻れない場合、フィニッシュ観戦を捨てる。"),
    ]
    return "\n".join(
        f"<article class='decision'><strong>{time}</strong><p>{escape(text)}</p></article>"
        for time, text in decisions
    )


def detail_links(active_key: str | None = None) -> str:
    links = [
        ("Move -01", "原ノ町駅→前泊", OPS_PAGES["move_m01"], "move_m01"),
        ("Move 00", "小高→会場", OPS_PAGES["move_00"], "move_00"),
        ("Move 01", "楢葉→富岡", OPS_PAGES["move_01"], "move_01"),
        ("Move 02", "富岡→馬事公苑", OPS_PAGES["move_02"], "move_02"),
        ("Move 03", "馬事公苑→楢葉", OPS_PAGES["move_03"], "move_03"),
    ]
    items = []
    for title, desc, href, key in links:
        class_name = "flow-step primary" if key == active_key else "flow-step"
        items.append(
            f'<a class="{class_name}" href="{escape(href, quote=True)}">'
            f"<strong>{escape(title)}</strong><span>{escape(desc)}</span></a>"
        )
    return "\n".join(items)


def nav_links(active_key: str = "main") -> str:
    primary_nav = [
        ("Main", OPS_PAGES["main"], "main"),
        ("Strategy", OPS_PAGES["strategy"], "strategy"),
    ]
    move_nav = [
        ("Move -01", OPS_PAGES["move_m01"], "move_m01"),
        ("Move 00", OPS_PAGES["move_00"], "move_00"),
        ("Move 01", OPS_PAGES["move_01"], "move_01"),
        ("Move 02", OPS_PAGES["move_02"], "move_02"),
        ("Move 03", OPS_PAGES["move_03"], "move_03"),
    ]
    primary_html = "\n".join(
        f'<a class="nav-button{" active" if key == active_key else ""}" href="{escape(href, quote=True)}">{escape(label)}</a>'
        for label, href, key in primary_nav
    )
    move_html = "\n".join(
        f'<a class="nav-flow-step{" active" if key == active_key else ""}" href="{escape(href, quote=True)}">{escape(label)}</a>'
        for label, href, key in move_nav
    )
    return f'<div class="nav-main-group">{primary_html}</div><div class="nav-move-flow">{move_html}</div>'


def bottom_nav(active_key: str = "main") -> str:
    links = [
        ("Main", OPS_PAGES["main"], "main"),
        ("Strategy", OPS_PAGES["strategy"], "strategy"),
        ("M-01", OPS_PAGES["move_m01"], "move_m01"),
        ("M00", OPS_PAGES["move_00"], "move_00"),
        ("M01", OPS_PAGES["move_01"], "move_01"),
        ("M02", OPS_PAGES["move_02"], "move_02"),
        ("M03", OPS_PAGES["move_03"], "move_03"),
    ]
    return "\n".join(
        f'<a class="{"active" if key == active_key else ""}" href="{escape(href, quote=True)}">{escape(label)}</a>'
        for label, href, key in links
    )


def sources() -> str:
    return "\n".join(
        [
            external_link("https://ucigranfondoworldseries.com/en/", "UCI GFWS"),
            external_link("https://ucigranfondoworldseries.com/en/fukushima/", "UCI GFWS Fukushima"),
            external_link("https://fukushima-cycle-series.jp/event5cp/397/", "大会参加者ガイド"),
            external_link("https://fukushima-cycle-series.jp/wp-content/uploads/2025/05/StartList_140km-Men-19-34.pdf", "公式スタートリスト MEN 19-34"),
            external_link("https://fukushima-cycle-series.jp/event5cp/395/", "公式タイムスケジュール"),
            external_link("https://fukushima-cycle-series.jp/event5cp/1654/", "公式交通規制"),
            external_link("https://ridewithgps.com/routes/53852010", "Ride with GPS"),
            external_link("https://timetables.jreast.co.jp/2606/timetable/tt0204/0204071.html", "JR東日本 上野駅時刻表（ひたち21号）"),
            external_link(google_search_url("ギークハウス小高"), "Google Maps ギークハウス小高"),
            external_link("https://www.town.naraha.lg.jp/cat426/009854.html", "楢葉町交通規制"),
            external_link("https://www.tomioka-town.jp/soshiki/shogaigakushu/9715.html", "富岡町交通規制"),
        ]
    )


def source_groups() -> str:
    groups = [
        (
            "UCI / Race",
            [
                ("https://ucigranfondoworldseries.com/en/", "UCI GFWS"),
                ("https://ucigranfondoworldseries.com/en/fukushima/", "UCI GFWS Fukushima"),
            ],
        ),
        (
            "大会公式",
            [
                ("https://fukushima-cycle-series.jp/event5cp/397/", "大会参加者ガイド"),
                (
                    "https://fukushima-cycle-series.jp/wp-content/uploads/2025/05/StartList_140km-Men-19-34.pdf",
                    "公式スタートリスト MEN 19-34",
                ),
                ("https://fukushima-cycle-series.jp/event5cp/395/", "公式タイムスケジュール"),
            ],
        ),
        (
            "移動・地図",
            [
                ("https://ridewithgps.com/routes/53852010", "Ride with GPS"),
                ("https://timetables.jreast.co.jp/2606/timetable/tt0204/0204071.html", "JR東日本 上野駅時刻表（ひたち21号）"),
                (google_search_url("ギークハウス小高"), "Google Maps ギークハウス小高"),
            ],
        ),
        (
            "交通規制",
            [
                ("https://fukushima-cycle-series.jp/event5cp/1654/", "公式交通規制"),
                ("https://www.town.naraha.lg.jp/cat426/009854.html", "楢葉町交通規制"),
                ("https://www.tomioka-town.jp/soshiki/shogaigakushu/9715.html", "富岡町交通規制"),
            ],
        ),
    ]
    cards = []
    for title, links in groups:
        link_html = "\n".join(external_link(href, label) for href, label in links)
        cards.append(
            f"""
          <article class="source-group">
            <h3>{escape(title)}</h3>
            <div class="sources">{link_html}</div>
          </article>"""
        )
    return "\n".join(cards)


def source_section() -> str:
    return f"""
    <section class="alt">
      <div class="wrap reveal">
        <h2>Sources</h2>
        <div class="source-groups">{source_groups()}</div>
      </div>
    </section>"""


def discord_logo_svg() -> str:
    return """
<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
  <path fill="currentColor" d="M20.3 4.4A19.8 19.8 0 0 0 15.4 2.9c-.2.4-.4.8-.6 1.2a18.3 18.3 0 0 0-5.5 0c-.2-.4-.4-.8-.6-1.2A19.7 19.7 0 0 0 3.7 4.4C.6 9 .1 13.5.5 18a19.9 19.9 0 0 0 6 3c.5-.6.9-1.3 1.2-2a12.8 12.8 0 0 1-1.9-.9l.4-.3c3.9 1.8 8.1 1.8 12 0l.4.3a12.2 12.2 0 0 1-1.9.9c.4.7.8 1.4 1.2 2a19.8 19.8 0 0 0 6-3c.5-5.2-.8-9.7-3.6-13.6ZM8.1 15.3c-1.2 0-2.1-1.1-2.1-2.4s1-2.4 2.1-2.4c1.2 0 2.2 1.1 2.1 2.4 0 1.3-1 2.4-2.1 2.4Zm7.9 0c-1.2 0-2.1-1.1-2.1-2.4s1-2.4 2.1-2.4c1.2 0 2.2 1.1 2.1 2.4 0 1.3-.9 2.4-2.1 2.4Z"/>
</svg>"""


def discord_format_heading() -> str:
    return f"""
          <a class="format-heading" href="{DISCORD_INVITE_URL}" target="_blank" rel="noopener" aria-label="Discord招待リンクを開く">
            <span class="discord-icon">{discord_logo_svg()}</span>
            <span class="discord-wordmark">Discord</span>
            <span class="format-heading-text">送信フォーマット</span>
          </a>"""


def map_lightbox() -> str:
    return """
  <div class="map-lightbox" id="map-lightbox" aria-hidden="true">
    <div class="map-lightbox-panel" role="dialog" aria-modal="true" aria-labelledby="map-lightbox-title">
      <div class="map-lightbox-head">
        <p class="map-lightbox-title" id="map-lightbox-title">交通規制マップ</p>
        <button class="map-lightbox-close" type="button" aria-label="全画面表示を閉じる">×</button>
      </div>
      <div class="map-lightbox-body">
        <img src="" alt="">
      </div>
    </div>
  </div>
  <script>
    (() => {
      window.addEventListener('message', (event) => {
        const data = event.data || {};
        if (data.type !== 'tdf-3d-scroll') return;
        const deltaY = Number(data.deltaY);
        if (!Number.isFinite(deltaY)) return;
        window.scrollBy({ top: deltaY, left: 0, behavior: 'auto' });
      });

      document.querySelectorAll('.animation-interaction-lock').forEach((lock) => {
        let touchY = null;
        lock.addEventListener('wheel', (event) => {
          event.preventDefault();
          window.scrollBy({
            top: event.deltaY,
            left: event.deltaX,
            behavior: 'auto'
          });
        }, { passive: false });
        lock.addEventListener('touchstart', (event) => {
          touchY = event.touches.length === 1 ? event.touches[0].clientY : null;
        }, { passive: true });
        lock.addEventListener('touchmove', (event) => {
          if (event.touches.length !== 1 || touchY === null) return;
          const nextY = event.touches[0].clientY;
          event.preventDefault();
          window.scrollBy({ top: touchY - nextY, left: 0, behavior: 'auto' });
          touchY = nextY;
        }, { passive: false });
        lock.addEventListener('touchend', () => { touchY = null; }, { passive: true });
        lock.addEventListener('touchcancel', () => { touchY = null; }, { passive: true });
      });

      const copyTextToClipboard = async (text) => {
        if (!text) return false;
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(text);
          return true;
        }
        const field = document.createElement('textarea');
        field.value = text;
        field.setAttribute('readonly', '');
        field.style.position = 'fixed';
        field.style.top = '-1000px';
        field.style.left = '-1000px';
        document.body.appendChild(field);
        field.focus();
        field.select();
        const ok = document.execCommand('copy');
        field.remove();
        return ok;
      };

      document.querySelectorAll('[data-copy-text]').forEach((button) => {
        button.addEventListener('click', async () => {
          const originalLabel = button.getAttribute('aria-label') || 'コピー';
          try {
            const ok = await copyTextToClipboard(button.dataset.copyText || '');
            button.classList.toggle('is-copied', ok);
            button.setAttribute('aria-label', ok ? 'コピー済み' : 'コピーに失敗');
          } catch (error) {
            button.classList.remove('is-copied');
            button.setAttribute('aria-label', 'コピーに失敗');
          }
          window.setTimeout(() => {
            button.setAttribute('aria-label', originalLabel);
            button.classList.remove('is-copied');
          }, 1300);
        });
      });

      document.querySelectorAll(
        '.briefing-copy, .ops-panel, .target-block, .mission-cards, .table-shell, .map-board, .hero-3d-board, .phase-map-card, .decision-grid, .protocol, .reg-card, .source-group, .animation-shell'
      ).forEach((target) => target.classList.add('reveal'));
      const revealTargets = document.querySelectorAll('.reveal');
      if (revealTargets.length) {
        if ('IntersectionObserver' in window) {
          const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
              if (!entry.isIntersecting) return;
              entry.target.classList.add('is-visible');
              observer.unobserve(entry.target);
            });
          }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
          revealTargets.forEach((target, index) => {
            target.style.transitionDelay = `${Math.min(index % 4, 3) * 45}ms`;
            observer.observe(target);
          });
          window.setTimeout(() => {
            revealTargets.forEach((target) => target.classList.add('is-visible'));
          }, 900);
        } else {
          revealTargets.forEach((target) => target.classList.add('is-visible'));
        }
      }

      const viewer = document.getElementById('map-lightbox');
      if (!viewer) return;
      const title = viewer.querySelector('.map-lightbox-title');
      const image = viewer.querySelector('.map-lightbox-body img');
      const closeButton = viewer.querySelector('.map-lightbox-close');
      let lastTrigger = null;

      const closeViewer = () => {
        viewer.classList.remove('open');
        viewer.setAttribute('aria-hidden', 'true');
        document.body.style.overflow = '';
        image.removeAttribute('src');
        image.removeAttribute('alt');
        if (lastTrigger) lastTrigger.focus();
      };

      document.querySelectorAll('[data-fullscreen-map]').forEach((button) => {
        button.addEventListener('click', () => {
          const source = button.querySelector('img');
          if (!source) return;
          lastTrigger = button;
          title.textContent = button.dataset.title || source.alt || '交通規制マップ';
          image.src = source.currentSrc || source.src;
          image.alt = source.alt || title.textContent;
          viewer.classList.add('open');
          viewer.setAttribute('aria-hidden', 'false');
          document.body.style.overflow = 'hidden';
          closeButton.focus();
        });
      });

      closeButton.addEventListener('click', closeViewer);
      viewer.addEventListener('click', (event) => {
        if (event.target === viewer) closeViewer();
      });
      document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && viewer.classList.contains('open')) closeViewer();
      });
    })();
  </script>"""


def page_shell(title: str, body: str, active_key: str) -> str:
    logo = make_ops_logo_data_url()
    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} | Swingby</title>
  <style>{css()}</style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="{escape(OPS_PAGES['main'], quote=True)}" aria-label="Swingby Ground Service Ops Dashboard">
        <img src="{logo}" alt="Swingby">
        <span><small>Operations Dashboard</small><strong>Swingby Ground Service</strong></span>
      </a>
      <nav class="nav" aria-label="ページナビゲーション">{nav_links(active_key)}</nav>
    </div>
  </header>
  {body}
  <footer class="footer">
    <div class="wrap">この資料はSwingby Ground Service用の非公式実施資料です。大会主催者、警察、自治体、現地スタッフの案内を必ず優先してください。</div>
  </footer>
  {map_lightbox()}
  <nav class="bottom-nav" aria-label="スマートフォン用ナビゲーション">{bottom_nav(active_key)}</nav>
</body>
</html>
"""


def status_pills(
    pills: list[str | tuple[str, str | None]],
    *,
    lime_first: bool = False,
) -> str:
    html_pills = []
    for i, pill in enumerate(pills):
        label, href = pill if isinstance(pill, tuple) else (pill, None)
        class_name = "status-pill"
        if lime_first and i == 0:
            class_name += " lime"
        if href:
            html_pills.append(
                f'<a class="{class_name}" href="{escape(href, quote=True)}" target="_blank" rel="noopener">{escape(label)}</a>'
            )
        else:
            html_pills.append(f'<span class="{class_name}">{escape(label)}</span>')
    return "\n".join(html_pills)


def hero(
    title: str,
    eyebrow: str,
    lead: str,
    pills: list[str | tuple[str, str | None]],
    extra_class: str = "",
) -> str:
    pill_html = status_pills(pills, lime_first=True)
    classes = "briefing page-briefing"
    if extra_class:
        classes += f" {extra_class}"
    return f"""
  <section class="{classes}">
    <div class="wrap briefing-grid">
      <div>
        <p class="section-label">{escape(eyebrow)}</p>
        <h1>{title}</h1>
        <p class="lead">{escape(lead)}</p>
        <div class="status-line">{pill_html}</div>
      </div>
    </div>
  </section>"""


def summary_table(rows: list[tuple[str, str]]) -> str:
    body = "\n".join(
        f"<tr><td data-label='Item'>{escape(label)}</td><td data-label='Detail'>{escape(value)}</td></tr>"
        for label, value in rows
    )
    return f"""
      <div class="table-shell">
        <table class="summary-table">
          <tbody>{body}</tbody>
        </table>
      </div>"""


def strategy_rows_html() -> str:
    rows = []
    for candidate, aim, timing, verdict, reason in STRATEGY_ROWS:
        rows.append(
            "<tr>"
            f"<td data-label='Candidate'>{escape(candidate)}</td>"
            f"<td data-label='Aim'>{escape(aim)}</td>"
            f"<td data-label='Timing'>{escape(timing)}</td>"
            f"<td data-label='Verdict'><span class='phase'>{escape(verdict)}</span></td>"
            f"<td data-label='Reason'><div class='gate'>{escape(reason)}</div></td>"
            "</tr>"
        )
    return "\n".join(rows)


def move_output_path(move: dict[str, object]) -> Path:
    return OUT / OPS_PAGES[str(move["key"])]


def move_href(key: str | None) -> str | None:
    if not key:
        return None
    return OPS_PAGES.get(key)


def move_pager(move: dict[str, object]) -> str:
    items = []
    prev_href = move_href(move.get("prev"))
    next_href = move_href(move.get("next"))
    if prev_href:
        items.append(("前の移動", prev_href, False))
    items.append((f"Move {move['number']}", OPS_PAGES[str(move["key"])], True))
    if next_href:
        items.append(("次の移動", next_href, False))
    return '<div class="move-pager">' + "\n".join(
        f'<a class="source-link{" active" if active else ""}" href="{escape(href, quote=True)}">{escape(label)}</a>'
        for label, href, active in items
    ) + "</div>"


def phase_tag_items(move: dict[str, object]) -> list[tuple[str, str | None]]:
    tag_groups: dict[str, list[tuple[str, str | None]]] = {
        "move_m01": [
            ("ひたち21号 20:26着", None),
            ("社用車回収", None),
            ("前泊移動", None),
            ("原ノ町駅周辺GS 営業中確認", google_search_url("原ノ町駅 周辺 ガソリンスタンド 営業中")),
            ("小高区・国道6号GS 営業中確認", google_search_url("南相馬市小高区 国道6号 ガソリンスタンド 営業中")),
            ("ギークハウス小高", google_search_url("ギークハウス小高")),
        ],
        "move_00": [
            ("03:10出発", None),
            ("早朝買い出し", None),
            ("会場入り", None),
            ("ギークハウス小高", google_search_url("ギークハウス小高")),
            ("小高区内コンビニ", google_search_url("小高駅 周辺 コンビニ 24時間")),
            ("浪江町・国道6号沿い", google_search_url("浪江町 国道6号 コンビニ 24時間")),
            ("楢葉町内コンビニ", google_search_url("楢葉町 コンビニ 24時間")),
            ("営業中スーパー確認", google_search_url("南相馬市小高区 スーパー 営業中")),
        ],
        "move_01": [("短距離移動", None), ("一般道移動", None), ("即撤収", None)],
        "move_02": [
            ("高速道路移動", None),
            ("常磐道優先", None),
            ("南相馬IC周辺コンビニ", google_search_url("南相馬IC 周辺 コンビニ")),
        ],
        "move_03": [
            ("高速道路移動", None),
            ("常磐道南下", None),
            ("南相馬IC周辺コンビニ", google_search_url("南相馬IC 周辺 コンビニ")),
            ("楢葉町内コンビニ", google_search_url("楢葉町 コンビニ 24時間")),
        ],
    }
    return [(f"移動枠 {move['window']}", None), *tag_groups.get(str(move["key"]), [])]


def phase_tags(move: dict[str, object]) -> str:
    return status_pills(phase_tag_items(move))


def move_hero_title(move: dict[str, object]) -> str:
    title = str(move["title"])
    if " → " not in title:
        return f"Move {escape(str(move['number']))}<br>{escape(title)}"
    origin, destination = title.split(" → ", 1)
    return (
        f"Move {escape(str(move['number']))}<br>"
        f"{escape(origin)}<br>"
        f"<span class=\"move-title-destination\">　→{escape(destination)}</span>"
    )


def move_route_duration(move: dict[str, object]) -> str:
    return MOVE_ROUTE_DURATION_LABELS.get(str(move["key"]), "")


def phase_map_card_ops(move: dict[str, object]) -> str:
    title = f"Move {move['number']} 移動コース"
    duration = move_route_duration(move)
    heading = f"{title}　所要時間 {duration}" if duration else title
    map_spec = move["map"]
    directions_url = google_directions_url(map_spec)
    embed_url = google_embed_url(map_spec)
    overlap_class = f"move-{str(move['key']).replace('_', '-')}-map-overlap"
    return f"""
      <article class="phase-map-card move-map-card hero-overlap {overlap_class}">
        <img src="{phase_map_data_url(move)}" alt="{escape(heading)} 実地図">
        <div class="phase-map-body">
          <h3>{escape(heading)}</h3>
          <p>{escape(map_spec['origin_label'])} → {escape(map_spec['destination_label'])}</p>
          <p>{escape(map_spec['summary'])}</p>
          <div class="map-actions">
            <a class="map-button" href="{escape(directions_url, quote=True)}" target="_blank" rel="noopener">Google Mapsで開く</a>
          </div>
          <details class="gmaps-details">
            <summary>Google Maps埋め込みを表示</summary>
            <iframe class="map-frame" title="{escape(heading)} Google Maps" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="{escape(embed_url, quote=True)}"></iframe>
          </details>
        </div>
      </article>"""


def reg_cards_ops(slugs: list[str]) -> str:
    if not slugs:
        return """
        <article class="reg-card">
          <div class="reg-head"><small>Ground Service Note</small><h3>このフェーズの大会規制図なし</h3></div>
          <p>前泊移動は大会当日の交通規制時間外として扱う。原ノ町駅前駐車場、社宅周辺、夜間移動の安全確認を優先する。</p>
        </article>"""
    docs = {doc["slug"]: doc for doc in make_regulation_docs()}
    cards = []
    for slug in slugs:
        doc = docs[slug]
        file_link = ""
        if doc.get("file_url"):
            file_link = f'<a class="source-link" href="{escape(doc["file_url"], quote=True)}" target="_blank" rel="noopener">原本PDF</a>'
        cards.append(
            f"""
        <article class="reg-card">
          <div class="reg-head"><small>{escape(doc["publisher"])}</small><h3>{escape(doc["title"])}</h3></div>
          <p>{escape(doc["summary"])}</p>
          <div class="reg-image-frame">
            <button class="reg-image-button" type="button" data-fullscreen-map data-title="{escape(doc["title"], quote=True)}">
              <img src="{doc["image_data"]}" alt="{escape(doc["title"])}">
            </button>
          </div>
          <div class="reg-links">
            <a class="source-link" href="{escape(doc["page_url"], quote=True)}" target="_blank" rel="noopener">発表ページ</a>
            {file_link}
          </div>
        </article>"""
        )
    return "\n".join(cards)


def supply_section(move: dict[str, object]) -> str:
    if not move.get("supply"):
        return ""
    places = [
        ("小高区内コンビニ", google_search_url("小高駅 周辺 コンビニ 24時間")),
        ("浪江町・国道6号沿いコンビニ", google_search_url("浪江町 国道6号 コンビニ 24時間")),
        ("楢葉町内コンビニ", google_search_url("楢葉町 コンビニ 24時間")),
        ("営業中スーパー確認", google_search_url("南相馬市小高区 スーパー 営業中")),
    ]
    links = "\n".join(
        f'<a href="{escape(href, quote=True)}" target="_blank" rel="noopener">{escape(label)}</a>'
        for label, href in places
    )
    return f"""
    <section class="overview-section">
      <div class="wrap">
        <h2>Supply Points</h2>
        <div class="supply-grid">{links}</div>
      </div>
    </section>"""


def strategy_page() -> str:
    body = f"""
  {hero(
      "Strategy<br>Route Selection",
      "Ground Service Strategy",
      "4回のランデブー成立性を優先し、追加地点を増やす案は交通規制、駐車、徒歩導線、楢葉帰還余白の観点で整理します。",
      ["採用: SP0→SP1→SP2→SP3", "追加地点は不採用", "成立性優先"],
  )}
  <main>
    <section>
      <div class="wrap strategy-grid">
        <div>
          <h2>Selection Basis</h2>
          {summary_table([
              ("対象", "パイロット 荒川景のみ。後続集団の観戦は目的に含めない。"),
              ("体制", "Ground Service 4名、teTra社用車 ダイハツ アトレー1台。"),
              ("採用ルート", "SP0 天神岬 → SP1 富岡 → SP2 南相馬市馬事公苑 → SP3 楢葉終盤。"),
              ("判断線", "05:05、06:05、07:12、08:20を超えた地点は追わない。"),
          ])}
        </div>
        <div class="map-board hero-overlap strategy-map-overlap">
          <img src="{overview_map_data_url()}" alt="Ground Service全体ルート実地図">
          <div class="legend">
            <span><i class="dot rider"></i>パイロットコース</span>
            <span><i class="dot car"></i>Ground Service車両</span>
            <span><i class="dot walk"></i>徒歩切替</span>
          </div>
        </div>
      </div>
    </section>

    <section class="alt flat-table-section">
      <div class="wrap">
        <div class="table-shell flat-table-shell">
          <div class="table-head"><h2>Rejected Options</h2><span class="table-caption">5回以上の可能性検証</span></div>
          <table>
            <thead><tr><th>Candidate</th><th>Aim</th><th>Timing</th><th>Verdict</th><th>Reason</th></tr></thead>
            <tbody>{strategy_rows_html()}</tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="adopted-animation">
      <div class="wrap">
        <div class="animation-shell">
          <iframe
            class="animation-frame"
            title="採用案 3Dマッピングアニメーション"
            src="tour_de_fukushima_2026_3d_course_intro.html"
            loading="lazy"
            allowfullscreen
          ></iframe>
          <div class="animation-interaction-lock" aria-hidden="true"></div>
        </div>
      </div>
    </section>
    {source_section()}
  </main>
"""
    return page_shell("Strategy - Swingby Ground Service", body, "strategy")


def move_page(move: dict[str, object]) -> str:
    attention = "\n".join(f"<li>{escape(item)}</li>" for item in move["attention"])
    phase_rows = [
        ("Timestamp", str(move["window"])),
        ("Objective", str(move["objective"])),
        ("Route", str(move["route"])),
        ("Gate", str(move["cut"])),
    ]
    body = f"""
  {hero(
      move_hero_title(move),
      "Ground Service Movement Phase",
      str(move["objective"]),
      phase_tag_items(move),
      "move-briefing",
  )}
  <main>
    <section>
      <div class="wrap strategy-grid">
        <div>
          <h2>Phase Summary</h2>
          {summary_table(phase_rows)}
          {move_pager(move)}
        </div>
        {phase_map_card_ops(move)}
      </div>
    </section>

    <section class="alt">
      <div class="wrap">
        <h2>Execution Notes</h2>
        <article class="info-card">
          <ul class="note-list">{attention}</ul>
        </article>
      </div>
    </section>
    {supply_section(move)}

    <section>
      <div class="wrap">
        <h2>Regulation Map Pack</h2>
        <div class="reg-grid">{reg_cards_ops(move["maps"])}</div>
      </div>
    </section>
    {source_section()}
  </main>
"""
    return page_shell(f"Move {move['number']} - Swingby Ground Service", body, str(move["key"]))


def html() -> str:
    logo = make_ops_logo_data_url()
    map_data = overview_map_data_url()
    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Swingby Ground Service in Tour de Fukushima 2026 | Navy Lime Ops</title>
  <style>{css()}</style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="{escape(OUTPUT.name, quote=True)}" aria-label="Swingby Ground Service Ops Dashboard">
        <img src="{logo}" alt="Swingby">
        <span><small>Operations Dashboard</small><strong>Swingby Ground Service</strong></span>
      </a>
      <nav class="nav" aria-label="ページナビゲーション">{nav_links()}</nav>
    </div>
  </header>

  <section class="briefing main-briefing">
    <div class="wrap briefing-grid">
      <div class="briefing-copy">
        <p class="section-label">Tour de Fukushima 2026 / GF140 / MEN 19-34</p>
        <h1>Swingby Ground Service<br>in Tour de Fukushima 2026</h1>
        <p class="lead">車移動を軸とした4名体制のGround Serviceでランデブー、状況共有、次地点への移動判断を行うための運用ダッシュボード。</p>
      </div>
    </div>
  </section>

  <main>
    <section class="overview-section main-overview-section">
      <div class="wrap dashboard-grid">
        <div class="mission-stack reveal">
          <aside class="ops-panel summary-above compact" aria-label="運用概要">
            <div class="ops-panel-head">
              <div><strong>Service Summary</strong><span>Public operations brief</span></div>
              <span>2026.06.14</span>
            </div>
            <div class="metric-grid">
              <div class="metric"><small>Pilot / No.</small><strong>荒川 景 / 128</strong></div>
              <div class="metric"><small>距離 / 獲得標高</small><strong>136.7km / +2342m</strong></div>
              <div class="metric"><small>出走クラス / 出走予定人数</small><strong>MEN 19-34 / 251名</strong></div>
              <div class="metric"><small>Start</small><strong>05:45</strong></div>
            </div>
          </aside>
          <div class="target-block reveal">
            <h2>Target: 世界選手権出場権の獲得</h2>
            <div class="card-row target-cards">
              <article class="info-card navy">
                <h3>獲得条件</h3>
                <p>各Age Group上位25%以内でゴール。19-34Groupのボーダーは62位。</p>
              </article>
            </div>
          </div>
          <div class="reveal">
            <h2>Service Mission</h2>
            <div class="card-row mission-cards">
              <article class="info-card navy">
                <h3>Rendezvous</h3>
                <p>SP0、SP1、SP2、SP3でパイロット 荒川景とランデブーし、先頭集団との距離などの情報を軸に短く声を掛ける。</p>
              </article>
              <article class="info-card accent">
                <h3>Status Share</h3>
                <p>通過時刻、位置、集団内ポジション、見た目の状態をチームへ即共有する。</p>
              </article>
            </div>
          </div>
        </div>
        <div class="hero-3d-board hero-overlap hero-3d-overlap reveal">
          <iframe
            class="hero-3d-frame"
            title="パイロット基準 3Dコースプレビュー"
            src="tour_de_fukushima_2026_3d_course_intro.html?embed=main&view=pilot"
            loading="lazy"
            allowfullscreen
          ></iframe>
        </div>
      </div>
    </section>

    <section class="alt flat-table-section schedule-section">
      <div class="wrap schedule-map-grid">
        <div class="table-shell flat-table-shell ops-schedule-shell reveal">
          <div class="table-head">
            <h2>Operations Schedule</h2>
          </div>
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Time</th>
                <th>Phase</th>
                <th>Team Position</th>
                <th>Course Point</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {schedule_rows()}
            </tbody>
          </table>
        </div>
        <div class="map-board schedule-map-board reveal">
          <img src="{map_data}" alt="Ground Service全体ルート実地図">
          <div class="legend">
            <span><i class="dot rider"></i>パイロットコース</span>
            <span><i class="dot car"></i>Ground Service車両</span>
            <span><i class="dot walk"></i>徒歩切替</span>
          </div>
        </div>
      </div>
    </section>

    <section class="gantt-section">
      <div class="wrap">
        <div class="gantt-head reveal">
          <h2>Decision Gates</h2>
          <span>主線スケジュールと切り替え条件</span>
        </div>
        {decision_gantt()}
      </div>
    </section>

    <section class="alt">
      <div class="wrap protocol reveal">
        <div>
          <h2>Information Protocol</h2>
          <ul class="protocol-list">
            <li>地点ID、時刻、ランデブー結果、集団位置を最初に送る。</li>
            <li>見た目の状態は短く具体的に書く。推測や長文実況は避ける。</li>
            <li>次アクションは「撤収」「待機」「見送り」「楢葉直行」のように共有。</li>
            <li>判断時刻を超えた地点は追わず、次の成立性を優先する。</li>
          </ul>
        </div>
        <div class="format-panel">
          {discord_format_heading()}
          <div class="format-box">
            <div class="format-sample">
              <button class="format-copy" type="button" data-copy-text="SP2 ランデブー&#10;集団前方、表情安定&#10;07:12までに撤収&#10;次は楢葉直行" aria-label="SP2の送信例文をコピー"></button>
              <span class="format-time">07:03</span>
              SP2 ランデブー<br>
              集団前方、表情安定<br>
              07:12までに撤収<br>
              次は楢葉直行
            </div>
            <div class="format-sample">
              <button class="format-copy" type="button" data-copy-text="SP1 撤収遅れ&#10;富岡離脱が06:05を超過&#10;SP2は見送り&#10;次は楢葉帰還準備" aria-label="SP1撤収遅れの送信例文をコピー"></button>
              <span class="format-time">06:07</span>
              SP1 撤収遅れ<br>
              富岡離脱が06:05を超過<br>
              SP2は見送り<br>
              次は楢葉帰還準備
            </div>
          </div>
        </div>
      </div>
    </section>

    {source_section()}
  </main>

  <footer class="footer">
    <div class="wrap">この資料はSwingby Ground Service用の非公式実施資料です。大会主催者、警察、自治体、現地スタッフの案内を必ず優先してください。</div>
  </footer>
  {map_lightbox()}
  <nav class="bottom-nav" aria-label="スマートフォン用ナビゲーション">{bottom_nav()}</nav>
</body>
</html>
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html(), encoding="utf-8")
    STRATEGY_OUTPUT.write_text(strategy_page(), encoding="utf-8")
    print(OUTPUT)
    print(STRATEGY_OUTPUT)
    for move in MOVES:
        path = move_output_path(move)
        path.write_text(move_page(move), encoding="utf-8")
        print(path)


if __name__ == "__main__":
    main()
