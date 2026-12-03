# -*- coding: utf-8 -*-
"""吉卜力风格界面样式与静态片段（Streamlit 原生 HTML/CSS）。"""

from __future__ import annotations

from textwrap import dedent

import streamlit as st

CSS = r"""
:root {
  --sky: #85c7de;
  --sky-soft: #dcf0f6;
  --paper: #fffaf0;
  --cream: #f8ecd1;
  --sage: #a9b388;
  --moss: #7d8f69;
  --forest: #557153;
  --brown: #8b6f5c;
  --ink: #3b352e;
  --muted: #6a5a4c;
  --coral: #d9634f;
  --coral-dark: #bf503e;
  --line: #ecdcb8;
  --shadow: 0 10px 30px rgba(85, 113, 83, .12);
}

html, body, [data-testid="stAppViewContainer"] {
  background:
    radial-gradient(circle at 12% 0%, #dcf0f6 0, transparent 42%),
    linear-gradient(180deg, #f2f5e8 0%, var(--cream) 100%) !important;
  background-attachment: fixed !important;
  color: var(--ink);
  font-family: "Microsoft YaHei", "PingFang SC", "Hiragino Sans GB",
    "Noto Sans CJK SC", "Source Han Sans SC", sans-serif;
}

[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu,
footer {
  display: none !important;
}

.block-container {
  max-width: 960px;
  padding: 20px 20px 44px;
}

h1, h2, h3, h4, p, li, label, button, input, textarea {
  font-family: inherit;
}

/* ---------------------------------------------------------------- 页头 */
.site-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px 14px;
  flex-wrap: wrap;
  padding: 4px 4px 14px;
}

a.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--forest);
  font-weight: 700;
  font-size: 17px;
  text-decoration: none;
}

a.brand:hover {
  color: var(--moss);
}

.brand-mark {
  width: 36px;
  height: 36px;
  border-radius: 13px;
  display: grid;
  place-items: center;
  color: #fff;
  background: var(--coral);
  box-shadow: 0 5px 14px rgba(217, 99, 79, .26);
  font-size: 17px;
}

a.brand small {
  display: block;
  margin-top: 1px;
  color: var(--brown);
  font-size: 11.5px;
  font-weight: 400;
  letter-spacing: .02em;
}

a.brand:hover small {
  color: var(--brown);
}

.head-right {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.nav-links {
  display: flex;
  gap: 2px;
  flex-wrap: wrap;
}

.nav-links a {
  color: var(--ink);
  text-decoration: none;
  padding: 6px 11px;
  border-radius: 999px;
  font-size: 14px;
}

.nav-links a:hover {
  background: rgba(255, 255, 255, .6);
}

.status-pill {
  color: var(--forest);
  background: #e4ecd3;
  border: 1px solid var(--sage);
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  white-space: nowrap;
}

/* ---------------------------------------------------------------- 首屏 */
.hero {
  position: relative;
  min-height: 430px;
  border-radius: 30px;
  overflow: hidden;
  background: #7cc4dc;
  box-shadow: 0 14px 38px rgba(85, 113, 83, .18);
  margin-bottom: 18px;
}

.hero-scene {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
}

.hero-scene-mobile {
  display: none;
}

.hero-copy {
  position: relative;
  z-index: 2;
  margin: 22px;
  max-width: 445px;
  background: rgba(255, 250, 240, .93);
  border: 1px solid rgba(236, 220, 184, .9);
  border-radius: 24px;
  padding: 20px 22px;
  box-shadow: 0 8px 24px rgba(60, 80, 60, .12);
}

.hero-kicker {
  margin: 0 0 6px;
  color: var(--brown);
  font-size: 13px;
}

.hero h1 {
  margin: 0 0 10px;
  color: #3f4a36;
  font-size: clamp(1.55rem, 3.2vw, 2.2rem);
  line-height: 1.28;
  letter-spacing: .01em;
}

.hero-sub {
  margin: 0 0 14px;
  color: var(--muted);
  font-size: 15px;
  line-height: 1.75;
}

.hero-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.btn-coral {
  display: inline-block;
  background: var(--coral);
  color: #fff !important;
  text-decoration: none;
  padding: 9px 18px;
  border-radius: 999px;
  font-size: 14px;
  font-weight: 600;
  box-shadow: 0 6px 16px rgba(217, 99, 79, .28);
  transition: transform .5s ease, background .5s ease, box-shadow .5s ease;
}

.btn-coral:hover {
  background: var(--coral-dark);
  transform: translateY(-2px) rotate(-.4deg);
  box-shadow: 0 10px 22px rgba(217, 99, 79, .34);
}

.btn-coral:active {
  transform: scale(.98);
}

.hero-note {
  color: var(--brown);
  font-size: 12px;
}

/* ---------------------------------------------------------------- 区块标题 */
.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  margin: 26px 4px 12px;
  scroll-margin-top: 18px;
}

.section-head h2 {
  margin: 0;
  color: var(--forest);
  font-size: 20px;
  letter-spacing: .01em;
}

.section-head p {
  margin: 4px 0 0;
  color: var(--muted);
  font-size: 14px;
  line-height: 1.6;
}

.stamp {
  display: inline-grid;
  place-items: center;
  min-width: 62px;
  height: 30px;
  padding: 0 10px;
  border: 2px dashed var(--coral);
  color: var(--coral);
  border-radius: 8px;
  font-size: 12px;
  letter-spacing: .12em;
  transform: rotate(-3deg);
  opacity: .9;
  white-space: nowrap;
}

.count-pill {
  color: var(--brown);
  font-size: 13px;
  background: rgba(255, 255, 255, .55);
  border: 1px solid var(--line);
  padding: 4px 10px;
  border-radius: 999px;
  white-space: nowrap;
}

/* ---------------------------------------------------------------- 示例明信片 */
.st-key-pc0, .st-key-pc1, .st-key-pc2 {
  height: 100%;
  background: var(--paper);
  border: 1px solid var(--line);
  border-radius: 22px;
  padding: 16px 18px 14px;
  box-shadow: 0 8px 24px rgba(85, 113, 83, .10);
  transition: transform .5s ease, box-shadow .5s ease, border-color .5s ease;
}

.st-key-pc0:hover, .st-key-pc1:hover, .st-key-pc2:hover {
  transform: translateY(-4px) rotate(-.35deg);
  border-color: #dcc99e;
  box-shadow: 0 14px 30px rgba(85, 113, 83, .16);
}

.pc-tag {
  display: inline-block;
  margin-bottom: 9px;
  padding: 3px 10px;
  border-radius: 999px;
  background: #f3eedf;
  color: var(--brown);
  font-size: 12px;
}

.st-key-pc0 .stButton button,
.st-key-pc1 .stButton button,
.st-key-pc2 .stButton button {
  width: 100%;
  min-height: 0;
  height: auto;
  padding: 0 !important;
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
  color: var(--ink) !important;
  text-align: left !important;
  justify-content: flex-start !important;
  white-space: normal !important;
  font-size: 15px !important;
  line-height: 1.65 !important;
}

.st-key-pc0 .stButton button p,
.st-key-pc1 .stButton button p,
.st-key-pc2 .stButton button p {
  text-align: left !important;
  font-weight: 600;
}

.st-key-pc0 .stButton button:hover,
.st-key-pc1 .stButton button:hover,
.st-key-pc2 .stButton button:hover {
  color: var(--forest) !important;
  background: transparent !important;
}

.st-key-pc0 .stButton button:focus-visible,
.st-key-pc1 .stButton button:focus-visible,
.st-key-pc2 .stButton button:focus-visible {
  outline: 3px solid var(--brown);
  outline-offset: 4px;
  border-radius: 8px;
}

/* ---------------------------------------------------------------- 对话 */
[data-testid="stChatMessage"] {
  background: var(--paper);
  border: 1px solid var(--line);
  border-radius: 22px;
  padding: 17px 20px 14px;
  box-shadow: 0 8px 22px rgba(85, 113, 83, .10);
  margin-bottom: 14px;
}

[data-testid="stChatMessage"]:has([data-role="user"]) {
  background: linear-gradient(180deg, #eff9fc, #e3f2f7);
  border-color: #c7e0e9;
  margin-left: 9%;
}

[data-testid="stChatMessage"]:has([data-role="assistant"]) {
  margin-right: 9%;
}

[data-testid="stChatMessageAvatarImage"] {
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
}

[data-testid="stChatMessageContent"] p {
  line-height: 1.78;
  margin-bottom: .68em;
}

[data-testid="stChatMessageContent"] p:last-child {
  margin-bottom: 0;
}

[data-testid="stChatMessageContent"] h1,
[data-testid="stChatMessageContent"] h2,
[data-testid="stChatMessageContent"] h3,
[data-testid="stChatMessageContent"] h4 {
  color: var(--forest);
  line-height: 1.4;
  margin: .7em 0 .4em;
}

[data-testid="stChatMessageContent"] h1 { font-size: 1.25rem; }
[data-testid="stChatMessageContent"] h2 { font-size: 1.12rem; }
[data-testid="stChatMessageContent"] h3 { font-size: 1.02rem; }

[data-testid="stChatMessageContent"] ul,
[data-testid="stChatMessageContent"] ol {
  padding-left: 1.25em;
  margin-bottom: .7em;
}

[data-testid="stChatMessageContent"] li {
  line-height: 1.72;
  margin-bottom: .22em;
}

[data-testid="stChatMessageContent"] strong {
  color: #3f4a36;
}

/* 开场白 */
.welcome {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  background: rgba(255, 250, 240, .88);
  border: 1px solid var(--line);
  border-radius: 22px;
  padding: 18px 20px;
  box-shadow: 0 8px 22px rgba(85, 113, 83, .10);
  margin-bottom: 16px;
}

.welcome-stamp {
  flex: 0 0 auto;
  width: 46px;
  height: 46px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: var(--cream);
  border: 2px solid var(--coral);
  color: var(--coral);
  font-size: 18px;
  font-weight: 700;
  transform: rotate(-6deg);
}

.welcome p {
  margin: 0 0 6px;
  line-height: 1.75;
}

.welcome-title {
  color: var(--forest);
  font-weight: 700;
}

.welcome-hint {
  color: var(--muted);
  font-size: 14px;
}

/* 加载状态 */
.thinking {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--moss);
  font-size: 14px;
  padding: 2px 0 4px;
}

.thinking::before {
  content: "";
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--moss);
  animation: ghibli-breathe 1.6s ease-in-out infinite;
}

@keyframes ghibli-breathe {
  0%, 100% { opacity: .35; transform: scale(.9); }
  50% { opacity: 1; transform: scale(1.05); }
}

/* ---------------------------------------------------------------- 行囊 / 设置 */
[data-testid="stExpander"] {
  background: rgba(255, 250, 240, .78);
  border: 1px solid var(--line);
  border-radius: 20px;
  box-shadow: none;
  overflow: hidden;
}

[data-testid="stExpander"] summary {
  color: var(--forest);
  font-weight: 600;
}

[data-testid="stExpander"] summary:hover {
  color: var(--moss);
}

.st-key-bag .stButton button {
  background: #fff !important;
  color: var(--coral) !important;
  border: 1.5px solid var(--coral) !important;
  border-radius: 999px !important;
  font-weight: 600;
}

.st-key-bag .stButton button:hover {
  background: #fff6f3 !important;
  border-color: var(--coral-dark) !important;
}

[data-testid="stSlider"] [role="slider"] {
  background: var(--paper) !important;
  border: 2px solid var(--moss) !important;
  box-shadow: 0 2px 6px rgba(85, 113, 83, .22) !important;
}

[data-testid="stSlider"] [role="slider"]:focus-visible {
  outline: 3px solid var(--brown);
  outline-offset: 2px;
}

/* ---------------------------------------------------------------- 输入框 */
.st-key-composer {
  margin-top: 4px;
}

[data-testid="stChatInput"] {
  background: var(--paper) !important;
  border: 1.5px solid #d9c9a6 !important;
  border-radius: 24px !important;
  box-shadow: 0 12px 30px rgba(85, 113, 83, .16) !important;
  padding: 6px 8px !important;
}

[data-testid="stChatInput"]:focus-within {
  border-color: var(--moss) !important;
  box-shadow: 0 0 0 3px rgba(125, 143, 105, .18),
    0 12px 30px rgba(85, 113, 83, .16) !important;
}

[data-testid="stChatInputTextArea"] {
  color: var(--ink) !important;
  font-size: 15px !important;
  line-height: 1.6 !important;
}

[data-testid="stChatInputTextArea"]::placeholder {
  color: #8a7a6a !important;
  opacity: 1;
}

[data-testid="stChatInputSubmitButton"] {
  background: var(--coral) !important;
  color: #fff !important;
  border-radius: 50% !important;
}

[data-testid="stChatInputSubmitButton"]:hover {
  background: var(--coral-dark) !important;
}

/* ---------------------------------------------------------------- 口令门 */
.gate-wrap {
  max-width: 560px;
  margin: 7vh auto 0;
  text-align: center;
}

.gate-mark {
  width: 62px;
  height: 62px;
  margin: 0 auto 12px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--cream);
  border: 2px solid var(--coral);
  color: var(--coral);
  font-size: 26px;
  transform: rotate(-5deg);
  box-shadow: 0 6px 18px rgba(217, 99, 79, .18);
}

.gate-wrap h1 {
  margin: 0 0 6px;
  color: var(--forest);
  font-size: 1.8rem;
  line-height: 1.3;
}

.gate-wrap p {
  margin: 0 0 18px;
  color: var(--muted);
  font-size: 14px;
  line-height: 1.7;
}

.st-key-gate [data-testid="stForm"] {
  background: rgba(255, 250, 240, .92);
  border: 1px solid var(--line);
  border-radius: 24px;
  padding: 18px;
  box-shadow: var(--shadow);
}

.st-key-gate [data-testid="stTextInput"] input {
  background: #fff !important;
  color: var(--ink) !important;
  border: 1.5px solid #d9c9a6 !important;
  border-radius: 14px !important;
  padding: 11px 14px !important;
  font-size: 15px !important;
}

.st-key-gate [data-testid="stTextInput"] input:focus {
  border-color: var(--moss) !important;
  box-shadow: 0 0 0 3px rgba(125, 143, 105, .18) !important;
}

.st-key-gate [data-testid="stFormSubmitButton"] button {
  background: var(--coral) !important;
  color: #fff !important;
  border: 0 !important;
  border-radius: 999px !important;
  min-height: 44px;
  font-weight: 600;
  box-shadow: 0 6px 16px rgba(217, 99, 79, .24) !important;
}

.st-key-gate [data-testid="stFormSubmitButton"] button:hover {
  background: var(--coral-dark) !important;
}

.gate-foot {
  margin-top: 14px;
  color: var(--brown);
  font-size: 12px;
  line-height: 1.7;
}

/* ---------------------------------------------------------------- 页脚 */
.site-foot {
  margin: 30px 4px 0;
  padding: 16px 0 6px;
  border-top: 1px solid rgba(139, 111, 92, .2);
  color: var(--muted);
  font-size: 12.5px;
  line-height: 1.75;
}

.site-foot p {
  margin: 0 0 5px;
}

.site-foot a {
  color: var(--forest);
}

/* ---------------------------------------------------------------- 开场动画 */
@keyframes intro-veil-out {
  0% {
    opacity: 1;
    visibility: visible;
  }

  100% {
    opacity: 0;
    visibility: hidden;
  }
}

@keyframes intro-cloud-part {
  0% {
    transform: translate3d(0, 0, 0) scale(.92);
    opacity: .96;
  }

  55% {
    opacity: .78;
  }

  100% {
    transform: translate3d(var(--dx, 0), var(--dy, 0), 0) scale(1.5);
    opacity: 0;
  }
}

@keyframes intro-plane-fly {
  0% {
    transform: translate3d(-24vw, 20vh, 0) rotate(6deg) scale(.62);
    opacity: 0;
  }

  10% {
    opacity: 1;
  }

  38% {
    transform: translate3d(10vw, -6vh, 0) rotate(-5deg) scale(.92);
  }

  72% {
    transform: translate3d(52vw, -34vh, 0) rotate(-11deg) scale(1.02);
  }

  100% {
    transform: translate3d(98vw, -64vh, 0) rotate(-7deg) scale(.88);
    opacity: 1;
  }
}

@keyframes intro-note-in {
  0% {
    opacity: 0;
    transform: translateY(8px);
  }

  18%,
  74% {
    opacity: 1;
    transform: translateY(0);
  }

  100% {
    opacity: 0;
    transform: translateY(-6px);
  }
}

.intro-veil {
  position: fixed;
  inset: 0;
  z-index: 2147483000;
  display: grid;
  place-items: center;
  overflow: hidden;
  background:
    radial-gradient(circle at 50% 44%, #d9f0ee 0%, #b6e0ea 30%, #8ccadd 64%, #6fb6cf 100%);
  animation: intro-veil-out .55s ease 3.05s forwards;
}

.intro-cloud {
  position: absolute;
  left: calc(50% + var(--x0, 0vw));
  top: calc(50% + var(--y0, 0vh));
  width: 78vmax;
  height: 54vmax;
  margin: -27vmax 0 0 -39vmax;
  background:
    radial-gradient(ellipse 46% 40% at 30% 60%, #ffffff 0%, rgba(255, 255, 255, .95) 44%, rgba(255, 255, 255, 0) 74%),
    radial-gradient(ellipse 44% 42% at 50% 46%, #ffffff 0%, rgba(255, 255, 255, .95) 44%, rgba(255, 255, 255, 0) 74%),
    radial-gradient(ellipse 40% 36% at 72% 62%, #ffffff 0%, rgba(255, 255, 255, .95) 44%, rgba(255, 255, 255, 0) 74%),
    radial-gradient(ellipse 62% 32% at 50% 76%, #ffffff 0%, rgba(255, 255, 255, .92) 48%, rgba(255, 255, 255, 0) 78%);
  filter: blur(14px);
  opacity: .97;
  animation: intro-cloud-part 3s cubic-bezier(.45, .05, .25, 1) forwards;
  will-change: transform, opacity;
}

.intro-cloud.c1 {
  --x0: -26vw;
  --y0: -10vh;
  --dx: -66vw;
  --dy: -24vh;
  animation-delay: .04s;
}

.intro-cloud.c2 {
  --x0: 26vw;
  --y0: -8vh;
  --dx: 68vw;
  --dy: -14vh;
  animation-delay: .1s;
}

.intro-cloud.c3 {
  --x0: -22vw;
  --y0: 14vh;
  --dx: -50vw;
  --dy: 38vh;
  animation-delay: .18s;
}

.intro-cloud.c4 {
  --x0: 24vw;
  --y0: 13vh;
  --dx: 56vw;
  --dy: 36vh;
  animation-delay: .08s;
}

.intro-cloud.c5 {
  --x0: 0vw;
  --y0: -18vh;
  --dx: 2vw;
  --dy: -52vh;
  animation-delay: .14s;
}

.intro-plane {
  position: absolute;
  left: 2vw;
  bottom: 6vh;
  width: clamp(88px, 13vw, 156px);
  height: auto;
  z-index: 2;
  filter: drop-shadow(0 14px 18px rgba(59, 53, 46, .18));
  animation: intro-plane-fly 2.95s cubic-bezier(.4, .04, .32, 1) .12s both;
  will-change: transform, opacity;
}

.intro-note {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 12vh;
  z-index: 3;
  margin: 0;
  color: var(--forest);
  font-size: 14px;
  letter-spacing: .18em;
  text-align: center;
  animation: intro-note-in 3.1s ease .1s both;
}

/* ---------------------------------------------------------------- 手机 */
@media (max-width: 720px) {
  .block-container {
    padding: 10px 12px 36px;
  }

  .site-head {
    padding: 4px 2px 10px;
  }

  a.brand {
    font-size: 16px;
  }

  .nav-links a {
    padding: 5px 8px;
    font-size: 13px;
  }

  .status-pill {
    display: none;
  }

  .hero {
    display: flex;
    flex-direction: column;
    min-height: 0;
    border-radius: 24px;
  }

  .hero-scene {
    position: relative;
    order: 2;
    height: 230px;
  }

  .hero-scene-mobile {
    display: block;
  }

  .hero > .hero-scene:not(.hero-scene-mobile) {
    display: none;
  }

  .hero-copy {
    order: 1;
    margin: 12px;
    max-width: none;
    padding: 16px;
    border-radius: 20px;
  }

  .hero h1 {
    font-size: 1.55rem;
  }

  .hero-sub {
    font-size: 14px;
  }

  .section-head {
    margin: 22px 2px 10px;
  }

  .section-head h2 {
    font-size: 18px;
  }

  .section-head p {
    font-size: 13px;
  }

  .stamp {
    display: none;
  }

  [data-testid="stChatMessage"]:has([data-role="user"]) {
    margin-left: 0;
  }

  [data-testid="stChatMessage"]:has([data-role="assistant"]) {
    margin-right: 0;
  }

  [data-testid="stChatMessage"] {
    padding: 14px 15px 12px;
  }

  [data-testid="stChatMessageContent"] p,
  [data-testid="stChatMessageContent"] li {
    line-height: 1.72;
  }

  .welcome {
    padding: 15px 15px;
  }

  .gate-wrap {
    margin-top: 5vh;
  }

  .intro-note {
    bottom: 22vh;
    font-size: 13px;
    letter-spacing: .14em;
  }
}

@media (prefers-reduced-motion: reduce) {
  .intro-veil {
    display: none;
  }

  .btn-coral,
  .st-key-pc0,
  .st-key-pc1,
  .st-key-pc2,
  [data-testid="stChatMessage"] {
    transition: none !important;
  }

  .thinking::before {
    animation: none;
    opacity: .8;
  }

  .btn-coral:hover,
  .st-key-pc0:hover,
  .st-key-pc1:hover,
  .st-key-pc2:hover {
    transform: none;
  }
}
"""

HERO_SVG = r"""
<svg class="hero-scene" viewBox="0 0 1200 520" preserveAspectRatio="xMidYMid slice"
     role="img" aria-label="原创插画：蓝天、云朵、草坡、红色邮筒和一架纸飞机">
  <defs>
    <linearGradient id="heroSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#7cc4dc"/>
      <stop offset=".62" stop-color="#b9e3ef"/>
      <stop offset="1" stop-color="#e8f4e8"/>
    </linearGradient>
    <linearGradient id="heroHill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#a9b388"/>
      <stop offset="1" stop-color="#7d8f69"/>
    </linearGradient>
    <linearGradient id="heroHillDeep" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#557153"/>
      <stop offset="1" stop-color="#3f5a3e"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="520" fill="url(#heroSky)"/>
  <circle cx="1005" cy="88" r="46" fill="#fff4cf" opacity=".95"/>
  <g fill="#fff" opacity=".9">
    <ellipse cx="300" cy="112" rx="82" ry="24"/>
    <ellipse cx="342" cy="93" rx="46" ry="28"/>
    <ellipse cx="258" cy="98" rx="34" ry="20"/>
  </g>
  <g fill="#fff" opacity=".72">
    <ellipse cx="595" cy="68" rx="56" ry="17"/>
    <ellipse cx="620" cy="55" rx="28" ry="18"/>
  </g>
  <g fill="#fff" opacity=".55">
    <ellipse cx="860" cy="168" rx="48" ry="14"/>
    <ellipse cx="882" cy="156" rx="24" ry="15"/>
  </g>
  <path d="M0 302 L128 196 L246 270 L382 164 L512 260 L648 202 L782 284 L922 184 L1058 272 L1200 214 V520 H0Z"
        fill="#a8bfc4" opacity=".68"/>
  <path d="M0 344 Q180 274 360 324 T720 304 T1200 324 V520 H0Z" fill="url(#heroHill)"/>
  <path d="M0 404 Q220 344 470 394 T900 364 T1200 394 V520 H0Z" fill="#7d8f69"/>
  <path d="M0 456 Q260 414 520 450 T1000 436 T1200 456 V520 H0Z" fill="url(#heroHillDeep)"/>
  <path d="M846 520 C858 462 930 432 962 394 C992 358 944 334 902 326"
        fill="none" stroke="#d9c9a6" stroke-width="28" stroke-linecap="round" opacity=".9"/>
  <path d="M846 520 C858 462 930 432 962 394 C992 358 944 334 902 326"
        fill="none" stroke="#fffaf0" stroke-width="3" stroke-linecap="round"
        stroke-dasharray="10 14" opacity=".75"/>
  <g fill="#3f5a3e" opacity=".92">
    <circle cx="86" cy="352" r="22"/>
    <circle cx="112" cy="360" r="15"/>
    <rect x="82" y="366" width="8" height="24" rx="4"/>
    <circle cx="1080" cy="338" r="25"/>
    <circle cx="1108" cy="348" r="16"/>
    <rect x="1076" y="354" width="9" height="26" rx="4"/>
  </g>
  <g transform="translate(952 300)">
    <rect x="0" y="30" width="14" height="66" rx="5" fill="#8b6f5c"/>
    <rect x="-26" y="0" width="76" height="38" rx="13" fill="#d9634f"/>
    <rect x="-19" y="10" width="36" height="5" rx="2.5" fill="#fffaf0" opacity=".86"/>
    <circle cx="32" cy="20" r="4" fill="#fffaf0" opacity=".86"/>
    <path d="M-26 38 Q12 48 50 38" fill="#bf503e" opacity=".55"/>
  </g>
  <g transform="translate(762 146) rotate(-12)">
    <path d="M0 0 L62 19 L19 28 L13 47 Z" fill="#fffaf0" stroke="#8b6f5c" stroke-width="1.3" stroke-linejoin="round"/>
    <path d="M62 19 L19 28" fill="none" stroke="#8b6f5c" stroke-width="1.3"/>
  </g>
  <path d="M700 206 C724 184 742 170 760 158" fill="none" stroke="#fffaf0"
        stroke-width="2.2" stroke-dasharray="2 9" stroke-linecap="round" opacity=".85"/>
  <g stroke="#6f8760" stroke-width="2.2" stroke-linecap="round" opacity=".65">
    <path d="M180 474 q6 -14 12 0"/>
    <path d="M198 480 q6 -12 12 0"/>
    <path d="M712 486 q6 -13 12 0"/>
    <path d="M736 492 q6 -12 12 0"/>
    <path d="M1034 470 q6 -14 12 0"/>
  </g>
</svg>
"""

# 手机竖屏时保留完整构图（信箱、纸飞机不被裁掉），上下多余区域用同色天空补齐。
HERO_SVG_MOBILE = HERO_SVG.replace(
    'class="hero-scene"', 'class="hero-scene hero-scene-mobile"'
).replace("xMidYMid slice", "xMidYMax meet")


def inject_css() -> None:
    st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)


def render_head() -> None:
    st.markdown(
        dedent(
            """
        <header class="site-head">
          <a class="brand" href="#top" aria-label="风之邮便局 首页">
            <span class="brand-mark" aria-hidden="true">✉</span>
            <span>风之邮便局<small>职场老姐姐 · 不灌鸡汤，只讲踩过的坑</small></span>
          </a>
          <div class="head-right">
            <nav class="nav-links" aria-label="页面导航">
              <a href="#postcards">示例</a>
              <a href="#letters">回信</a>
              <a href="#bag">行囊</a>
            </nav>
            <span class="status-pill">内测中</span>
          </div>
        </header>
        """
        ),
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    html = (
        '<section class="hero" id="top" aria-labelledby="hero-title">'
        + HERO_SVG
        + HERO_SVG_MOBILE.strip()
        + """
<div class="hero-copy">
  <p class="hero-kicker">风之邮便局 · 慢车站</p>
  <h1 id="hero-title">把卡在心里的话，<br>寄给有风的地方。</h1>
  <p class="hero-sub">
    不灌鸡汤，只讲踩过的坑。说说你现在的卡点——
    是领导让你难受了，是同事，还是你自己心里那关过不去？
  </p>
  <div class="hero-actions">
    <a class="btn-coral" href="#postcards">先挑一张明信片</a>
    <span class="hero-note">190 段真实经验 · 慢慢说，不着急</span>
  </div>
</div>
</section>
"""
    )
    st.markdown(html, unsafe_allow_html=True)


def render_section_head(anchor: str, title: str, subtitle: str, stamp: str = "", count: int | None = None) -> None:
    right = f'<span class="count-pill">{count} 封</span>' if count is not None else (
        f'<span class="stamp">{stamp}</span>' if stamp else ""
    )
    st.markdown(
        dedent(
            f"""
        <div class="section-head" id="{anchor}">
          <div>
            <h2>{title}</h2>
            <p>{subtitle}</p>
          </div>
          {right}
        </div>
        """
        ),
        unsafe_allow_html=True,
    )


def render_welcome() -> None:
    st.markdown(
        dedent(
            """
        <div class="welcome">
          <div class="welcome-stamp" aria-hidden="true">邮</div>
          <div>
            <p class="welcome-title">来了啊。</p>
            <p>别急着把话说漂亮，先说清你现在卡在哪儿。领导、同事，还是你自己心里那关？</p>
            <p class="welcome-hint">上面三张明信片，挑一张最像你的；也可以直接在下面写。</p>
          </div>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    st.markdown(
        dedent(
            """
        <div class="site-foot">
          <p>回答由 AI 结合 190 条真实职场文案生成，仅供参考，不替代专业建议。页面里的「寄信」只是比喻，不会真的寄出；对话只保存在当前浏览器会话。</p>
          <p>
            界面风格参考公开的吉卜力风格示例，本项目为 Streamlit 原生 HTML/CSS 实现，未接入 Anime UI 的 React 组件。
            Anime UI · Anime UI Team / a10x-dev · MIT。
          </p>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )


def render_intro() -> None:
    """登录成功后的纸飞机开场，只应由 app.py 在首次进入时调用一次。"""
    st.markdown(
        dedent(
            """
        <div class="intro-veil" aria-hidden="true">
          <span class="intro-cloud c1"></span>
          <span class="intro-cloud c2"></span>
          <span class="intro-cloud c3"></span>
          <span class="intro-cloud c4"></span>
          <span class="intro-cloud c5"></span>
          <svg class="intro-plane" viewBox="0 0 140 120" role="presentation">
            <path d="M12 74 L128 10 L86 112 L62 76 Z" fill="#fffaf0" stroke="#3b352e" stroke-width="3" stroke-linejoin="round"/>
            <path d="M62 76 L128 10 L50 58 Z" fill="#f8ecd1" stroke="#3b352e" stroke-width="3" stroke-linejoin="round"/>
            <path d="M62 76 L86 112 L50 58 Z" fill="#ecdcb8" stroke="#3b352e" stroke-width="3" stroke-linejoin="round"/>
          </svg>
          <p class="intro-note">信，正在飞过来…</p>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )
