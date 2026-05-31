<template>
  <router-view />
</template>

<style>
/* ===== CSS Variables ===== */
:root {
  --bg-base: #0A0E14;
  --bg-card: #0d1525;
  --bg-sidebar: #060e20;
  --bg-header: #0b1528;
  --text-primary: #FFFFFF;
  --text-secondary: #A0A0A0;
  --text-dim: #6888b0;
  --accent: #1890FF;
  --accent-hover: #40a9ff;
  --border-color: rgba(24,144,255,0.2);
  --row-odd-bg: #0f1e35;
  --row-odd-text: #FFFFFF;
  --row-even-bg: #eef4ff;
  --row-even-text: #1A1A1A;
  --row-border: #1e2d45;
}

/* Light mode overrides */
body.light-mode {
  --bg-base: #F0F4FF;
  --bg-card: #FFFFFF;
  --bg-sidebar: #001529;
  --bg-header: #002142;
  --text-primary: #001529;
  --text-secondary: #5a6b80;
  --text-dim: #7a8e9e;
  --accent: #1890FF;
  --border-color: rgba(24,144,255,0.3);
  --row-odd-bg: #FFFFFF;
  --row-odd-text: #1A1A1A;
  --row-even-bg: #E8F0FE;
  --row-even-text: #1A1A1A;
  --row-border: #d0dcf0;
}

/* ===== Base Reset ===== */
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 0;
  background: var(--bg-base);
  font-family: 'PingFang SC', 'Microsoft YaHei', -apple-system, BlinkMacSystemFont, sans-serif;
  color: var(--text-primary);
  transition: background 0.3s, color 0.3s;
}

/* ===== Scrollbar ===== */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: rgba(0,0,0,0.2); }
::-webkit-scrollbar-thumb { background: rgba(24,144,255,0.3); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(24,144,255,0.5); }

/* ===== Global Table Overrides ===== */
/* Header */
.el-table th.el-table__cell {
  background: #091221 !important;
  color: #FFFFFF !important;
  font-weight: 700 !important;
  font-size: 13px !important;
  border-bottom: 2px solid var(--accent) !important;
  border-right-color: #1e2d45 !important;
}
/* All cells */
.el-table .el-table__cell {
  border-bottom: 1px solid var(--row-border) !important;
  border-right-color: #1e2d45 !important;
}
/* Odd rows (default) */
.el-table .el-table__body tr {
  background: var(--row-odd-bg) !important;
}
.el-table .el-table__body tr td .cell {
  color: var(--row-odd-text) !important;
  font-size: 13px !important;
}
/* Even rows (striped) */
.el-table .el-table__body tr.el-table__row--striped {
  background: var(--row-even-bg) !important;
}
.el-table .el-table__body tr.el-table__row--striped td .cell {
  color: var(--row-even-text) !important;
}
/* Hover */
.el-table .el-table__body tr:hover td {
  background: rgba(24,144,255,0.12) !important;
}
.el-table .el-table__body tr:hover td .cell {
  color: #FFFFFF !important;
}
/* Table background */
.el-table, .el-table__inner-wrapper, .el-table__body-wrapper {
  background: transparent !important;
}
.el-table::before { background: var(--row-border) !important; }

/* ===== Dropdown ===== */
.el-select-dropdown {
  background: #0d1e38 !important;
  border-color: rgba(24,144,255,0.25) !important;
}
.el-select-dropdown__item {
  color: #c0d4f0 !important;
}
.el-select-dropdown__item.hover,
.el-select-dropdown__item:hover {
  background: rgba(24,144,255,0.15) !important;
  color: #FFFFFF !important;
}
.el-select-dropdown__item.selected {
  color: #40a9ff !important;
  background: rgba(24,144,255,0.2) !important;
  font-weight: 600;
}
.el-popper.is-light {
  background: #0d1e38 !important;
  border-color: rgba(24,144,255,0.25) !important;
}
.el-popper__arrow::before {
  background: #0d1e38 !important;
  border-color: rgba(24,144,255,0.25) !important;
}

/* ===== Status Tags ===== */
.el-tag--danger {
  background: #FF4D00 !important;
  border-color: #FF4D00 !important;
  color: #FFFFFF !important;
  font-weight: 600;
}
.el-tag--warning {
  background: #FA8C16 !important;
  border-color: #FA8C16 !important;
  color: #2A1000 !important;
  font-weight: 600;
}
.el-tag--success {
  background: #00B96B !important;
  border-color: #00B96B !important;
  color: #FFFFFF !important;
  font-weight: 600;
}
.el-tag--info {
  background: #4A6080 !important;
  border-color: #4A6080 !important;
  color: #FFFFFF !important;
  font-weight: 600;
}

/* ===== Dialog & MessageBox ===== */
.el-message-box {
  background: #0c1a34 !important;
  border: 1px solid rgba(24,144,255,0.3) !important;
}
.el-message-box__title { color: #FFFFFF !important; }
.el-message-box__content { color: #c0d4f0 !important; }
.el-message-box__btns .el-button--primary { color: #FFFFFF !important; }

.el-dialog {
  background: #0c1a34 !important;
  border: 1px solid rgba(24,144,255,0.25) !important;
}
.el-dialog__title { color: #FFFFFF !important; font-weight: 700; }
.el-divider { border-color: rgba(24,144,255,0.2) !important; }
.el-dialog__headerbtn .el-dialog__close { color: #A0A0A0 !important; }

/* ===== Form Inputs (global) ===== */
.el-input__wrapper,
.el-textarea__inner,
.el-select__wrapper {
  background: rgba(255,255,255,0.04) !important;
  border: 1px solid rgba(24,144,255,0.35) !important;
  box-shadow: 0 0 0 2px rgba(24,144,255,0.08) !important;
  color: #FFFFFF !important;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.el-input__wrapper:hover,
.el-textarea__inner:hover,
.el-select__wrapper:hover {
  border-color: rgba(24,144,255,0.6) !important;
}
.el-input__wrapper.is-focus,
.el-textarea__inner:focus,
.el-select__wrapper.is-focused {
  border-color: #1890FF !important;
  box-shadow: 0 0 0 3px rgba(24,144,255,0.2) !important;
}
.el-input__inner,
.el-textarea__inner,
.el-select__placeholder { color: #FFFFFF !important; }
.el-input__placeholder { color: #6888b0 !important; }

/* Light mode — table */
body.light-mode .el-table th.el-table__cell {
  background: #002952 !important;
  color: #FFFFFF !important;
  border-bottom-color: #1890FF !important;
}
body.light-mode .el-table .el-table__body tr { background: #FFFFFF !important; }
body.light-mode .el-table .el-table__body tr td .cell { color: #1A1A1A !important; }
body.light-mode .el-table .el-table__body tr.el-table__row--striped { background: #E8F0FE !important; }
body.light-mode .el-table .el-table__body tr.el-table__row--striped td .cell { color: #001529 !important; }
body.light-mode .el-table .el-table__body tr:hover td .cell { color: #001529 !important; }
body.light-mode .el-input__wrapper,
body.light-mode .el-textarea__inner,
body.light-mode .el-select__wrapper {
  background: #FFFFFF !important;
  border-color: #1890FF !important;
  color: #1A1A1A !important;
}
body.light-mode .el-input__inner,
body.light-mode .el-textarea__inner { color: #1A1A1A !important; }
</style>
