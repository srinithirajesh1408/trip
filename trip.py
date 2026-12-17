from contextlib import closing
from datetime import date
from email.message import Message
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hashlib
import hmac
from io import BytesIO
import json
import math
import os
import re
import secrets
import shutil
import sqlite3
import subprocess
import threading
import time
from urllib.parse import urlsplit


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f6f7f4">
  <title>Wayfarer — Your trip, beautifully together</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {
      color-scheme: light;
      --ink: #202c29;
      --muted: #818b85;
      --line: #e9ece8;
      --paper: #ffffff;
      --canvas: #f6f7f4;
      --green: #2f6654;
      --green-dark: #244e40;
      --mint: #eaf2eb;
      --orange: #e3a168;
      --shadow: 0 12px 35px rgba(39, 62, 50, .055);
      --hero-shade: rgba(250,248,243,.82);
      --hero-mid: rgba(250,246,238,.50);
      --hero-base: #ebe8dc;
      --hero-far: #d7e5df;
      --hero-text: #3e4c44;
      --hero-muted: rgba(55,69,61,.78);
      --wonder-fill: rgba(119,132,112,.40);
      --wonder-stroke: rgba(255,255,255,.82);
      --wonder-caption: rgba(54,66,59,.65);
    }
    body[data-place-theme="great-wall"] { --green:#a36f69; --green-dark:#79514d; --mint:#f4e8e4; --hero-shade:rgba(251,241,237,.82); --hero-mid:rgba(248,226,217,.46); --hero-base:#f2dcd3; --hero-far:#ead5ce; --wonder-fill:rgba(178,117,101,.44); }
    body[data-place-theme="petra"] { --green:#a56f69; --green-dark:#76504b; --mint:#f4e9e6; --hero-shade:rgba(251,241,237,.82); --hero-mid:rgba(249,225,216,.46); --hero-base:#f2d8cf; --hero-far:#e6c6bd; --wonder-fill:rgba(179,112,96,.46); }
    body[data-place-theme="colosseum"] { --green:#a37463; --green-dark:#765346; --mint:#f4ece6; --hero-shade:rgba(250,243,235,.82); --hero-mid:rgba(248,231,217,.46); --hero-base:#f1dfd1; --hero-far:#e6d1c3; --wonder-fill:rgba(166,116,91,.45); }
    body[data-place-theme="chichen-itza"] { --green:#66836a; --green-dark:#48634d; --mint:#eaf1e7; --hero-shade:rgba(246,249,239,.82); --hero-mid:rgba(226,240,218,.46); --hero-base:#e4eedc; --hero-far:#d1e4d1; --wonder-fill:rgba(104,143,97,.43); }
    body[data-place-theme="machu-picchu"] { --green:#648171; --green-dark:#466052; --mint:#eaf1eb; --hero-shade:rgba(244,249,243,.82); --hero-mid:rgba(224,239,226,.46); --hero-base:#dcebe0; --hero-far:#c9dfd4; --wonder-fill:rgba(89,132,105,.43); }
    body[data-place-theme="taj-mahal"] { --green:#9a7954; --green-dark:#72583d; --mint:#f3ede1; --hero-shade:rgba(251,247,237,.84); --hero-mid:rgba(248,235,211,.48); --hero-base:#f5ead4; --hero-far:#e9ddc9; --wonder-fill:rgba(166,135,86,.46); }
    body[data-place-theme="christ-redeemer"], body[data-place-theme="tropical"] { --green:#5d8290; --green-dark:#42616c; --mint:#e8f1f2; --hero-shade:rgba(241,249,249,.83); --hero-mid:rgba(218,240,240,.48); --hero-base:#dceef0; --hero-far:#cce5e5; --wonder-fill:rgba(80,139,145,.42); }
    body[data-place-theme="japan"] { --green:#a66e75; --green-dark:#794d54; --mint:#f4e9eb; --hero-shade:rgba(251,244,246,.83); --hero-mid:rgba(247,227,233,.48); --hero-base:#f6e5e8; --hero-far:#ead5df; --wonder-fill:rgba(172,113,130,.43); }
    body[data-place-theme="europe"] { --green:#647896; --green-dark:#485970; --mint:#eaf0f5; --hero-shade:rgba(245,248,251,.83); --hero-mid:rgba(226,235,246,.48); --hero-base:#e4eaf3; --hero-far:#d3ddea; --wonder-fill:rgba(102,127,158,.43); }
    body[data-place-theme="alpine"] { --green:#66808e; --green-dark:#485d68; --mint:#e9f0f2; --hero-shade:rgba(244,249,251,.84); --hero-mid:rgba(223,237,244,.48); --hero-base:#e0ebf1; --hero-far:#cfdee8; --wonder-fill:rgba(103,139,157,.44); }
    body[data-place-theme="desert"] { --green:#a17b4c; --green-dark:#735a39; --mint:#f4eddf; --hero-shade:rgba(251,247,237,.84); --hero-mid:rgba(249,235,208,.48); --hero-base:#f5ead5; --hero-far:#ead9bd; --wonder-fill:rgba(175,133,75,.46); }
    body[data-place-theme="savanna"] { --green:#8a8051; --green-dark:#675f3d; --mint:#f1efdf; --hero-shade:rgba(250,249,237,.83); --hero-mid:rgba(240,235,207,.48); --hero-base:#f0ebd5; --hero-far:#e4dfc4; --wonder-fill:rgba(154,142,83,.44); }
    body[data-place-theme="forest"] { --green:#5f806b; --green-dark:#435d4d; --mint:#e9f1e9; --hero-shade:rgba(244,249,242,.83); --hero-mid:rgba(224,238,220,.48); --hero-base:#e1eddc; --hero-far:#ccdfce; --wonder-fill:rgba(88,132,94,.44); }
    body[data-place-theme="americas"] { --green:#66818a; --green-dark:#485e64; --mint:#eaf0f1; --hero-shade:rgba(245,249,249,.83); --hero-mid:rgba(224,237,239,.48); --hero-base:#e2edef; --hero-far:#d0e0e2; --wonder-fill:rgba(97,133,140,.43); }
    * { box-sizing: border-box; }
    [hidden] { display: none !important; }
    body { margin: 0; background: var(--canvas); color: var(--ink); font-family: "DM Sans", sans-serif; font-size: 14px; }
    button, input, select { font: inherit; }
    button { cursor: pointer; }
    :focus-visible { outline: 3px solid rgba(47,102,84,.55); outline-offset: 2px; }
    .landing-screen { min-height: 100vh; overflow: hidden; background: #f7f8f4; }
    body.landing-mode .landing-screen { display: block; }
    body.landing-mode .auth-screen, body.landing-mode .setup-screen, body.landing-mode .app { display: none; }
    .landing-nav { width: min(100% - 48px, 1220px); min-height: 82px; display: flex; align-items: center; justify-content: space-between; gap: 24px; margin: 0 auto; border-bottom: 1px solid rgba(43,72,57,.09); }
    .landing-brand { display: inline-flex; align-items: center; gap: 10px; color: var(--ink); font: 800 20px "Manrope", sans-serif; letter-spacing: -.8px; text-decoration: none; }
    .landing-brand .brand-mark { width: 34px; height: 34px; }
    .landing-nav-links { display: flex; align-items: center; gap: 29px; }
    .landing-nav-links a { color: #647169; font-size: 12px; font-weight: 600; text-decoration: none; }
    .landing-nav-links a:hover { color: var(--green); }
    .landing-nav-actions { display: flex; align-items: center; gap: 15px; }
    .landing-signin { padding: 8px 0; border: 0; color: #526259; background: transparent; font-size: 12px; font-weight: 700; }
    .landing-hero { width: min(100% - 48px, 1220px); min-height: 590px; display: grid; grid-template-columns: minmax(0, .92fr) minmax(460px, 1.08fr); align-items: center; gap: clamp(32px, 6vw, 82px); padding: 54px 0 72px; margin: 0 auto; }
    .landing-copy { position: relative; z-index: 1; }
    .landing-eyebrow { display: inline-flex; align-items: center; gap: 8px; padding: 8px 12px; margin-bottom: 22px; border: 1px solid #dfe9df; border-radius: 30px; color: #52705c; background: #fff; font-size: 10px; font-weight: 700; letter-spacing: .07em; text-transform: uppercase; }
    .landing-eyebrow::before { width: 7px; height: 7px; content: ""; border-radius: 50%; background: #81a386; box-shadow: 0 0 0 4px #edf4ed; }
    .landing-copy h1 { max-width: 610px; margin: 0 0 17px; font: 700 clamp(42px, 5.3vw, 68px)/1.07 "Manrope", sans-serif; letter-spacing: -3.4px; }
    .landing-copy h1 span { color: #66836d; }
    .landing-copy > p { max-width: 500px; margin: 0; color: #758078; font-size: 15px; line-height: 1.8; }
    .landing-actions { display: flex; flex-wrap: wrap; align-items: center; gap: 15px; margin-top: 29px; }
    .landing-actions .button { min-height: 48px; padding: 0 19px; font-size: 12px; }
    .landing-text-link { color: #637168; font-size: 11px; font-weight: 600; text-decoration: none; }
    .landing-text-link:hover { color: var(--green); text-decoration: underline; }
    .landing-note { display: flex; align-items: center; gap: 9px; margin-top: 26px; color: #89938c; font-size: 10px; }
    .landing-note span { color: #66836d; font-size: 13px; }
    .landing-art { position: relative; min-height: 450px; isolation: isolate; }
    .landing-art::before { position: absolute; inset: 20px 6px 12px 26px; z-index: -2; content: ""; border-radius: 48% 52% 38% 42% / 39% 37% 63% 61%; background: linear-gradient(145deg, #f3ded6 0%, #e9e9d8 44%, #d9e8df 100%); transform: rotate(-3deg); }
    .landing-art::after { position: absolute; top: 3px; right: 0; z-index: -1; width: 112px; height: 112px; content: ""; border-radius: 50%; background: #f5e9c9; opacity: .8; }
    .landing-landscape { position: absolute; inset: 15px 0 0 17px; width: calc(100% - 17px); height: calc(100% - 15px); }
    .landing-trip-card { position: absolute; right: -9px; bottom: 31px; width: min(310px, 76%); padding: 19px 20px 16px; border: 1px solid rgba(232,237,230,.9); border-radius: 15px; background: rgba(255,255,255,.94); box-shadow: 0 18px 48px rgba(44,68,53,.13); backdrop-filter: blur(12px); }
    .landing-trip-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding-bottom: 13px; border-bottom: 1px solid #edf0ec; }
    .landing-trip-top span { color: #859087; font-size: 9px; font-weight: 700; letter-spacing: .09em; }
    .landing-trip-top strong { color: #4a7659; font-size: 9px; }
    .landing-trip-card h2 { margin: 13px 0 2px; font: 700 18px "Manrope", sans-serif; letter-spacing: -.5px; }
    .landing-trip-card > p { margin: 0 0 13px; color: #8a948c; font-size: 10px; }
    .landing-stop { display: grid; grid-template-columns: 48px 15px 1fr; gap: 7px; align-items: start; min-height: 36px; }
    .landing-stop time { padding-top: 2px; color: #7d8980; font-size: 9px; }
    .landing-stop i { position: relative; width: 9px; height: 9px; margin-top: 2px; border: 2px solid #81a386; border-radius: 50%; background: white; }
    .landing-stop:not(:last-child) i::after { position: absolute; top: 7px; left: 1px; width: 1px; height: 24px; content: ""; background: #dce7dc; }
    .landing-stop strong { color: #526158; font-size: 9px; font-weight: 600; }
    .landing-trust { display: flex; align-items: center; justify-content: center; gap: clamp(18px, 5vw, 63px); flex-wrap: wrap; padding: 20px 24px; border-top: 1px solid rgba(43,72,57,.08); border-bottom: 1px solid rgba(43,72,57,.08); color: #77837a; background: rgba(255,255,255,.55); font-size: 10px; font-weight: 600; }
    .landing-trust span { display: inline-flex; align-items: center; gap: 8px; }
    .landing-trust b { color: #66836d; font-size: 14px; }
    .landing-section { padding: 83px 24px; }
    .landing-section-inner { width: min(100%, 1120px); margin: 0 auto; }
    .landing-section-heading { max-width: 650px; margin: 0 auto 37px; text-align: center; }
    .landing-section-heading > span { color: #68816d; font-size: 10px; font-weight: 700; letter-spacing: .13em; text-transform: uppercase; }
    .landing-section-heading h2 { margin: 11px 0 10px; font: 700 clamp(27px, 3.3vw, 39px)/1.2 "Manrope", sans-serif; letter-spacing: -1.3px; }
    .landing-section-heading p { margin: 0; color: #7a857d; font-size: 13px; line-height: 1.7; }
    .landing-steps { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 17px; }
    .landing-step { min-height: 192px; padding: 23px; border: 1px solid #e9eee8; border-radius: 13px; background: #fff; }
    .landing-step-icon { width: 39px; height: 39px; display: grid; place-items: center; margin-bottom: 22px; border-radius: 11px; color: #56775f; background: #eef4ed; font-size: 17px; }
    .landing-step:nth-child(2) .landing-step-icon { color: #9b765b; background: #f7efe6; }
    .landing-step:nth-child(3) .landing-step-icon { color: #667b93; background: #edf1f6; }
    .landing-step h3 { margin: 0 0 7px; font: 700 14px "Manrope", sans-serif; }
    .landing-step p { max-width: 300px; margin: 0; color: #7d8880; font-size: 11px; line-height: 1.7; }
    .landing-feature-section { padding-top: 12px; }
    .landing-features { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    .landing-feature { display: flex; align-items: flex-start; gap: 14px; padding: 19px; border-radius: 11px; background: #fff; }
    .landing-feature-check { width: 22px; height: 22px; display: grid; place-items: center; flex: 0 0 auto; border-radius: 50%; color: #52705c; background: #edf4ed; font-size: 11px; }
    .landing-feature strong { display: block; margin-bottom: 4px; font-size: 12px; }
    .landing-feature p { margin: 0; color: #7d8880; font-size: 10px; line-height: 1.6; }
    .landing-cta { padding: 55px 24px; background: linear-gradient(120deg, #eaf1e9, #f4ede3); }
    .landing-cta-inner { width: min(100%, 1060px); display: flex; align-items: center; justify-content: space-between; gap: 24px; margin: 0 auto; }
    .landing-cta h2 { margin: 0 0 7px; font: 700 clamp(25px, 3.2vw, 36px) "Manrope", sans-serif; letter-spacing: -1.2px; }
    .landing-cta p { margin: 0; color: #718078; font-size: 12px; }
    .landing-footer { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 23px max(24px, calc((100% - 1170px) / 2)); color: #89938c; font-size: 10px; }
    .landing-footer a { color: #66786b; text-decoration: none; }
    .landing-footer a:hover { text-decoration: underline; }
    .auth-screen { min-height: 100vh; display: none; place-items: center; padding: 22px; background: radial-gradient(ellipse at 70% 8%, #e8efe7 0, transparent 38%), var(--canvas); }
    body.auth-mode .auth-screen { display: grid; }
    body.auth-mode .app { display: none; }
    body.auth-mode .landing-screen { display: none; }
    .auth-card { width: min(100%, 410px); padding: 30px; border: 1px solid #edf0ec; border-radius: 17px; background: white; box-shadow: var(--shadow); }
    .auth-card .brand { margin: 0 0 27px; padding: 0; }
    .auth-card h1 { font-size: 25px; }
    .auth-card > p { margin: 0 0 22px; color: var(--muted); font-size: 12px; line-height: 1.65; }
    .auth-card .form-field { margin-bottom: 14px; }
    .auth-error { margin: 0 0 12px; color: #a63d30; font-size: 11px; }
    .auth-switch { padding: 8px 0; border: 0; color: var(--green); background: transparent; font-size: 11px; font-weight: 700; }
    .auth-footnote { margin: 16px 0 0 !important; color: #8a948c !important; font-size: 10px !important; }
    .setup-screen { min-height: 100vh; display: none; justify-items: center; padding: 30px 18px 50px; background: radial-gradient(ellipse at 85% 0, #e8efe7 0, transparent 38%), var(--canvas); }
    body.setup-mode .setup-screen { display: grid; }
    body.setup-mode .auth-screen, body.setup-mode .app { display: none; }
    .setup-shell { width: min(100%, 900px); }
    .setup-brand { margin: 0 0 23px; }
    .setup-panel { padding: clamp(20px, 4vw, 34px); border: 1px solid #edf0ec; border-radius: 16px; background: #fff; box-shadow: var(--shadow); }
    .setup-panel h1 { font-size: clamp(23px, 3vw, 30px); }
    .setup-panel > p { max-width: 620px; color: var(--muted); font-size: 12px; line-height: 1.65; }
    .setup-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 14px; }
    .setup-choice { min-width: 0; padding: 12px; margin: 0 0 13px; border: 1px solid #e8ece8; border-radius: 9px; }
    .setup-choice legend { padding: 0 5px; color: #66726a; font-size: 10px; font-weight: 700; }
    .setup-options { display: flex; flex-wrap: wrap; gap: 8px 12px; }
    .setup-option { display: inline-flex; align-items: center; gap: 6px; color: #58655c; font-size: 10px; }
    .setup-option input { accent-color: var(--green); }
    .setup-error { margin: 0 0 12px; color: #a63d30; font-size: 11px; }
    .plan-cards { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 15px; }
    .plan-card { display: flex; flex-direction: column; padding: 19px; border: 1px solid #e5ebe5; border-radius: 12px; background: #fff; }
    .plan-card h2 { margin: 0 0 6px; font: 700 16px "Manrope", sans-serif; }
    .plan-card > p { margin: 0 0 12px; color: var(--muted); font-size: 11px; line-height: 1.55; }
    .plan-meta { padding: 10px 0; margin-bottom: 10px; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); color: #59665d; font-size: 10px; line-height: 1.8; }
    .plan-days { flex: 1; display: grid; gap: 10px; margin-bottom: 16px; }
    .plan-day { padding-left: 10px; border-left: 2px solid #dfe9df; }
    .plan-day strong { display: block; margin-bottom: 4px; font-size: 10px; }
    .plan-day span { display: block; color: var(--muted); font-size: 10px; line-height: 1.5; }
    .plan-place { display: grid; gap: 2px; margin-bottom: 7px; }
    .plan-place .plan-place-title { color: #536158; font-weight: 600; }
    .plan-place-label { color: var(--green) !important; font-size: 8px !important; font-weight: 700; letter-spacing: .08em; }
    .plan-warning { padding: 10px 12px; margin: 15px 0 0 !important; border-radius: 8px; color: #76664d !important; background: #faf6ef; font-size: 10px !important; }
    .app { display: flex; min-height: 100vh; }
    .sidebar { width: 238px; flex: 0 0 238px; padding: 28px 17px 20px; background: #fff; border-right: 1px solid #eef0ec; display: flex; flex-direction: column; }
    .brand { display: flex; align-items: center; gap: 10px; padding: 0 11px; margin-bottom: 43px; font: 800 20px "Manrope", sans-serif; letter-spacing: -.8px; }
    .brand-mark { width: 31px; height: 31px; display: grid; place-items: center; color: white; background: var(--green); border-radius: 10px; font-size: 18px; transform: rotate(-7deg); }
    .nav-label { padding: 0 12px; margin: 0 0 10px; color: #a1a8a2; font-size: 10px; font-weight: 700; letter-spacing: 1.4px; }
    .nav-list { display: grid; gap: 5px; }
    .nav-item { width: 100%; padding: 11px 12px; display: flex; gap: 12px; align-items: center; color: #78817b; border: 0; border-radius: 9px; background: transparent; text-align: left; font-size: 13px; font-weight: 600; transition: background .18s, color .18s; }
    .nav-item:hover { background: #f6f8f5; color: var(--ink); }
    .nav-item.active { color: var(--green-dark); background: var(--mint); }
    .nav-icon { width: 18px; text-align: center; font-size: 16px; }
    .side-bottom { margin-top: auto; }
    .help-card { margin: 0 2px 18px; padding: 17px 15px; border-radius: 13px; background: #f4f6f2; }
    .help-card .help-icon { font-size: 20px; }
    .help-card strong { display: block; margin: 10px 0 5px; font: 700 12px "Manrope", sans-serif; }
    .help-card p { margin: 0; color: var(--muted); font-size: 11px; line-height: 1.6; }
    .profile { display: flex; align-items: center; gap: 10px; padding: 14px 9px 0; border-top: 1px solid var(--line); }
    .avatar { width: 34px; height: 34px; display: grid; place-items: center; flex: 0 0 auto; border-radius: 50%; color: #6a533b; background: #efddcb; font-size: 12px; font-weight: 700; }
    .profile-copy { min-width: 0; flex: 1; }
    .profile-copy strong { display: block; overflow: hidden; font-size: 12px; text-overflow: ellipsis; white-space: nowrap; }
    .profile-copy span { color: var(--muted); font-size: 10px; }
    .main { width: calc(100% - 238px); min-width: 0; max-width: 1550px; margin: 0 auto; padding: 29px clamp(22px, 4vw, 58px) 50px; }
    .topbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 31px; }
    .crumb { color: #8c958e; font-size: 11px; font-weight: 700; letter-spacing: .9px; }
    .crumb span { color: #c1c7c1; padding: 0 8px; }
    .top-actions { display: flex; align-items: center; gap: 12px; }
    .today { color: #727d76; font-size: 12px; }
    .icon-button { width: 35px; height: 35px; display: grid; place-items: center; border: 1px solid var(--line); border-radius: 50%; color: #66736b; background: #fff; }
    .icon-button:hover { color: var(--green); border-color: #c7d8cd; }
    .mobile-brand { display: none; }
    .page-heading { display: flex; align-items: end; justify-content: space-between; gap: 20px; margin-bottom: 22px; }
    h1, h2, h3, p { margin-top: 0; }
    h1 { margin-bottom: 5px; font: 700 clamp(23px, 2.7vw, 30px) "Manrope", sans-serif; letter-spacing: -1.1px; }
    .subheading { margin: 0; color: var(--muted); font-size: 13px; }
    .button { min-height: 39px; display: inline-flex; align-items: center; justify-content: center; gap: 8px; padding: 0 15px; border: 1px solid transparent; border-radius: 8px; font-size: 12px; font-weight: 700; transition: transform .18s, background .18s; }
    .button:hover { transform: translateY(-1px); }
    .button-primary { color: white; background: var(--green); }
    .button-primary:hover { background: var(--green-dark); }
    .button-light { color: var(--ink); background: white; border-color: rgba(255,255,255,.55); }
    .button-outline { color: var(--green); background: white; border-color: #dce5de; }
    .button-small { min-height: 32px; padding: 0 11px; font-size: 11px; }
    .hero { position: relative; overflow: hidden; min-height: 235px; display: flex; align-items: center; padding: 32px 38px; margin-bottom: 19px; border-radius: 16px; color: var(--hero-text); background: linear-gradient(90deg, var(--hero-shade) 0%, var(--hero-mid) 45%, rgba(255,255,255,.06) 100%), linear-gradient(145deg, var(--hero-base), var(--hero-far)); transition: background .35s ease; }
    .hero::after { position: absolute; top: -98px; right: 12%; width: 300px; height: 300px; content: ""; border: 1px solid rgba(255,255,255,.4); border-radius: 50%; box-shadow: 0 0 0 38px rgba(255,255,255,.18), 0 0 0 78px rgba(255,255,255,.11); pointer-events: none; }
    .wonder-panorama { position: absolute; inset: 0; z-index: 0; width: 100%; height: 100%; opacity: .96; pointer-events: none; }
    .wonder-panorama .wonder-figure { fill: var(--wonder-fill); stroke: var(--wonder-stroke); stroke-width: 3; opacity: .62; transition: opacity .3s, filter .3s; }
    .wonder-panorama .wonder-caption { fill: var(--wonder-caption); stroke: none; font: 700 10px "DM Sans", sans-serif; letter-spacing: 1px; text-anchor: middle; }
    .hero[data-wonder="great-wall"] [data-wonder="great-wall"],
    .hero[data-wonder="petra"] [data-wonder="petra"],
    .hero[data-wonder="colosseum"] [data-wonder="colosseum"],
    .hero[data-wonder="chichen-itza"] [data-wonder="chichen-itza"],
    .hero[data-wonder="machu-picchu"] [data-wonder="machu-picchu"],
    .hero[data-wonder="taj-mahal"] [data-wonder="taj-mahal"],
    .hero[data-wonder="christ-redeemer"] [data-wonder="christ-redeemer"] { opacity: .96; filter: drop-shadow(0 0 9px rgba(255,255,255,.72)); }
    .hero-content { position: relative; z-index: 1; max-width: 510px; }
    .eyebrow { display: inline-flex; align-items: center; gap: 7px; padding: 6px 9px; margin-bottom: 13px; color: var(--hero-text); border: 1px solid rgba(90,104,96,.18); border-radius: 5px; background: rgba(255,255,255,.42); font-size: 9px; font-weight: 700; letter-spacing: 1.3px; }
    .theme-label { padding-left: 7px; border-left: 1px solid rgba(90,104,96,.3); color: var(--hero-muted); }
    .hero h2 { margin: 0 0 6px; font: 700 clamp(26px, 3.5vw, 38px) "Manrope", sans-serif; letter-spacing: -1.5px; }
    .hero-meta { margin: 0; color: var(--hero-muted); font-size: 12px; }
    .hero-footer { display: flex; align-items: center; gap: 17px; margin-top: 21px; }
    .hero-footer .button { min-height: 35px; font-size: 11px; }
    .travelers { display: flex; align-items: center; }
    .traveler { width: 27px; height: 27px; display: grid; place-items: center; margin-left: -6px; border: 2px solid rgba(255,255,255,.88); border-radius: 50%; color: #553d32; background: #f2d5bf; font-size: 8px; font-weight: 700; }
    .traveler:first-child { margin-left: 0; background: #dfc8a9; }
    .traveler:nth-child(2) { background: #c6d6c6; }
    .traveler:nth-child(3) { background: #e6bbab; }
    .traveler-label { margin-left: -10px; color: var(--hero-muted); font-size: 10px; }
    .stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-bottom: 23px; }
    .stat-card { min-width: 0; min-height: 88px; display: flex; align-items: center; gap: 13px; padding: 16px 18px; border: 1px solid #edf0ec; border-radius: 12px; background: white; }
    .stat-card > div { min-width: 0; }
    .stat-icon { width: 38px; height: 38px; display: grid; place-items: center; flex: 0 0 auto; border-radius: 11px; background: #eff5ef; font-size: 18px; }
    .stat-card:nth-child(2) .stat-icon { background: #fbf2e9; }
    .stat-card:nth-child(3) .stat-icon { background: #eef1f7; }
    .stat-label { margin-bottom: 4px; color: var(--muted); font-size: 10px; }
    .stat-value { font: 700 17px "Manrope", sans-serif; letter-spacing: -.4px; }
    .stat-note { margin-left: auto; color: var(--green); font-size: 10px; font-weight: 700; white-space: nowrap; }
    .content-grid { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(255px, .9fr); gap: 18px; }
    .stack { display: grid; align-content: start; gap: 17px; }
    .card { padding: 19px; border: 1px solid #edf0ec; border-radius: 12px; background: white; }
    .card-heading { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 17px; }
    .card-heading h3 { margin: 0; font: 700 13px "Manrope", sans-serif; letter-spacing: -.2px; }
    .text-link { padding: 3px 0; border: 0; color: var(--green); background: transparent; font-size: 10px; font-weight: 700; }
    .text-link:hover { color: var(--green-dark); text-decoration: underline; }
    .day-heading { display: flex; align-items: center; gap: 11px; padding: 10px 11px; margin-bottom: 12px; border-radius: 8px; background: #f6f8f5; }
    .day-num { width: 31px; height: 31px; display: grid; place-items: center; border-radius: 8px; color: var(--green); background: white; font: 700 12px "Manrope", sans-serif; }
    .day-copy strong { display: block; font-size: 11px; }
    .day-copy span { color: var(--muted); font-size: 10px; }
    .activity-list { display: grid; gap: 0; }
    .activity { display: grid; grid-template-columns: 58px 18px 1fr auto; gap: 8px; align-items: start; min-height: 64px; }
    .activity-time { padding-top: 2px; color: #7d8880; font-size: 10px; }
    .activity-marker { position: relative; height: 100%; display: flex; justify-content: center; }
    .activity-marker::before { width: 7px; height: 7px; margin-top: 4px; content: ""; border: 2px solid #8da996; border-radius: 50%; background: white; z-index: 1; }
    .activity:not(:last-child) .activity-marker::after { position: absolute; top: 13px; bottom: -3px; width: 1px; content: ""; background: #e7ece7; }
    .activity-info > .activity-place-label { display: block; margin-bottom: 3px; color: var(--green); font-size: 8px; font-weight: 700; letter-spacing: .08em; }
    .activity-info strong { display: block; margin-bottom: 4px; font-size: 11px; font-weight: 600; }
    .activity-info > span { color: var(--muted); font-size: 10px; }
    .activity-links { display: flex; flex-wrap: wrap; gap: 9px; margin-top: 5px; }
    .activity-links a { color: var(--green); font-size: 10px; font-weight: 600; text-decoration: underline; text-underline-offset: 2px; }
    .activity-kind { padding: 4px 7px; border-radius: 5px; color: #6e8976; background: #f0f5ef; font-size: 9px; }
    .journey { display: grid; gap: 0; }
    .journey-row { display: grid; grid-template-columns: 22px 1fr; gap: 11px; }
    .journey-line { position: relative; display: flex; justify-content: center; }
    .journey-line::after { position: absolute; top: 19px; bottom: -5px; width: 1px; content: ""; background: #e4e9e4; }
    .journey-row:last-child .journey-line::after { display: none; }
    .journey-dot { width: 11px; height: 11px; margin-top: 4px; border: 2px solid #83a28c; border-radius: 50%; background: white; }
    .journey-row:last-child .journey-dot { border-color: #d6a77c; }
    .journey-copy { padding-bottom: 18px; }
    .journey-copy strong { display: block; margin-bottom: 4px; font-size: 11px; }
    .journey-copy span { color: var(--muted); font-size: 10px; }
    .packing-preview { display: grid; gap: 12px; }
    .pack-line { display: flex; align-items: center; gap: 9px; color: #56625a; font-size: 10px; }
    .check { width: 15px; height: 15px; display: grid; place-items: center; flex: 0 0 auto; border: 1px solid #dfe5df; border-radius: 4px; color: white; background: white; font-size: 9px; }
    .check.done { border-color: var(--green); background: var(--green); }
    .progress { height: 5px; overflow: hidden; border-radius: 5px; background: #edf0ec; }
    .progress-fill { height: 100%; border-radius: inherit; background: #71917a; transition: width .2s; }
    .progress-copy { display: flex; justify-content: space-between; margin: -4px 0 0; color: var(--muted); font-size: 9px; }
    .budget-row { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 12px; }
    .budget-row strong { font: 700 18px "Manrope", sans-serif; }
    .budget-row span { color: var(--muted); font-size: 10px; }
    .budget-bar { display: flex; height: 8px; overflow: hidden; gap: 3px; margin-bottom: 13px; border-radius: 8px; }
    .budget-bar span { border-radius: 4px; background: #82a18a; }
    .budget-bar span:nth-child(2) { background: #e4b78e; }
    .budget-bar span:nth-child(3) { background: #bac8d0; }
    .budget-bar span:nth-child(4) { background: #d2c49c; }
    .budget-foot { display: flex; justify-content: space-between; color: var(--muted); font-size: 9px; }
    .trip-view { display: none; }
    .trip-view.active { display: block; }
    .view-intro { display: flex; align-items: end; justify-content: space-between; gap: 12px; margin: 4px 0 20px; }
    .view-intro h2 { margin: 0 0 5px; font: 700 23px "Manrope", sans-serif; letter-spacing: -.7px; }
    .view-intro p { margin: 0; color: var(--muted); font-size: 12px; }
    .day-tabs { display: flex; gap: 8px; overflow-x: auto; padding: 2px 0 13px; }
    .day-tab { min-width: 75px; padding: 10px 11px; border: 1px solid var(--line); border-radius: 8px; color: #737e76; background: white; text-align: left; }
    .day-tab strong { display: block; margin-bottom: 2px; font: 700 11px "Manrope", sans-serif; }
    .day-tab span { font-size: 9px; }
    .day-tab.active { color: white; border-color: var(--green); background: var(--green); }
    .itinerary-card { padding: 21px; }
    .itinerary-card .activity { min-height: 78px; grid-template-columns: 66px 20px 1fr auto auto; }
    .empty-state { padding: 27px 12px; color: var(--muted); text-align: center; font-size: 12px; }
    .packing-layout { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    .packing-group { padding: 17px; border: 1px solid #edf0ec; border-radius: 11px; background: white; }
    .packing-group h3 { margin: 0 0 14px; font: 700 12px "Manrope", sans-serif; }
    .packing-group .pack-line { min-height: 33px; border-bottom: 1px solid #f1f3f0; font-size: 11px; }
    .packing-group .pack-line:last-child { border-bottom: 0; }
    .pack-line button { width: 100%; display: flex; align-items: center; gap: 9px; padding: 5px 0; border: 0; color: inherit; background: none; text-align: left; }
    .pack-line .packed { color: #a0aaa3; text-decoration: line-through; }
    .add-pack-row { display: flex; gap: 8px; margin-top: 13px; }
    .add-pack-row input { min-width: 0; flex: 1; }
    .form-control { width: 100%; height: 39px; padding: 0 11px; border: 1px solid #e1e6e1; border-radius: 7px; outline: none; color: var(--ink); background: white; font-size: 12px; }
    .form-control:focus { border-color: #82a18a; box-shadow: 0 0 0 3px rgba(92,133,103,.11); }
    .form-label { display: block; margin: 0 0 6px; color: #66726a; font-size: 10px; font-weight: 700; }
    .form-field { margin-bottom: 13px; }
    .form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 11px; }
    .budget-summary { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 17px; }
    .budget-stat { padding: 15px; border: 1px solid var(--line); border-radius: 10px; background: white; }
    .budget-stat span { display: block; margin-bottom: 6px; color: var(--muted); font-size: 10px; }
    .budget-stat strong { font: 700 17px "Manrope", sans-serif; }
    .expense-row { display: grid; grid-template-columns: 35px 1fr auto; gap: 10px; align-items: center; padding: 12px 0; border-bottom: 1px solid #f0f2ef; }
    .expense-row:last-child { border-bottom: 0; }
    .expense-icon { width: 34px; height: 34px; display: grid; place-items: center; border-radius: 9px; background: #f4f6f2; }
    .expense-copy strong { display: block; margin-bottom: 3px; font-size: 11px; }
    .expense-copy span { color: var(--muted); font-size: 9px; }
    .expense-amount { font-size: 11px; font-weight: 700; }
    .trip-detail-card { padding: 18px 19px; border: 1px solid #edf0ec; border-radius: 12px; background: white; }
    .stay-meal-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    .stay-entry, .meal-entry { padding: 12px 0; border-bottom: 1px solid #f0f2ef; }
    .stay-entry:last-child, .meal-entry:last-child { border-bottom: 0; }
    .entry-title-row { display: flex; align-items: start; justify-content: space-between; gap: 8px; }
    .stay-entry strong, .meal-entry strong { display: block; margin-bottom: 4px; font-size: 11px; }
    .stay-entry span, .meal-entry span { display: block; color: var(--muted); font-size: 10px; line-height: 1.5; }
    .status-tag { display: inline-flex !important; width: fit-content; padding: 4px 7px; margin-top: 7px; border-radius: 5px; color: #52705c !important; background: #edf4ed; font-size: 9px !important; }
    .assistant-shell { overflow: hidden; border: 1px solid #edf0ec; border-radius: 13px; background: white; }
    .assistant-note { padding: 12px 17px; color: #627568; border-bottom: 1px solid var(--line); background: #f5f8f4; font-size: 10px; }
    .assistant-messages { min-height: 220px; max-height: 430px; display: flex; flex-direction: column; gap: 11px; overflow-y: auto; padding: 18px; }
    .assistant-message { max-width: 88%; padding: 11px 13px; border-radius: 11px; color: #45554a; background: #f2f5f1; font-size: 11px; line-height: 1.6; white-space: pre-line; }
    .assistant-message.user { align-self: flex-end; color: white; background: var(--green); }
    .assistant-quick { display: flex; flex-wrap: wrap; gap: 7px; padding: 0 17px 14px; }
    .assistant-quick button { padding: 7px 10px; border: 1px solid #e1e8e1; border-radius: 16px; color: #52705c; background: white; font-size: 10px; }
    .assistant-form { display: flex; gap: 8px; padding: 14px 17px; border-top: 1px solid var(--line); }
    .assistant-form input { flex: 1; }
    .detail-row { display: flex; justify-content: space-between; gap: 12px; padding: 10px 0; border-bottom: 1px solid #f1f3f0; font-size: 11px; }
    .detail-row:last-child { border: 0; }
    .detail-row span { color: var(--muted); }
    dialog { width: min(440px, calc(100% - 30px)); max-height: 88vh; padding: 0; overflow: auto; border: 0; border-radius: 14px; box-shadow: 0 20px 70px rgba(23,39,30,.25); }
    dialog::backdrop { background: rgba(24,38,31,.45); backdrop-filter: blur(2px); }
    .modal-head { display: flex; align-items: center; justify-content: space-between; padding: 19px 21px 14px; border-bottom: 1px solid var(--line); }
    .modal-head h2 { margin: 0; font: 700 16px "Manrope", sans-serif; }
    .modal-body { padding: 17px 21px 21px; }
    .modal-close { width: 27px; height: 27px; border: 0; border-radius: 50%; color: #768178; background: #f2f4f1; font-size: 17px; }
    .modal-actions { display: flex; justify-content: end; gap: 8px; margin-top: 17px; }
    .toast { position: fixed; right: 22px; bottom: 22px; z-index: 5; padding: 12px 16px; border-radius: 9px; color: white; background: #294f40; box-shadow: var(--shadow); font-size: 12px; opacity: 0; transform: translateY(8px); pointer-events: none; transition: .2s; }
    .toast.show { opacity: 1; transform: translateY(0); }
    .footer-note { padding-top: 15px; color: #9aa39c; text-align: center; font-size: 9px; }
    @media (max-width: 980px) {
      .sidebar { width: 205px; flex-basis: 205px; }
      .main { width: calc(100% - 205px); padding-right: 24px; padding-left: 24px; }
      .content-grid { grid-template-columns: minmax(0, 1.35fr) minmax(220px, .8fr); gap: 12px; }
      .card { padding: 16px; }
      .hero { padding: 28px; }
      .stats { gap: 10px; }
      .stat-card { gap: 9px; padding: 13px 12px; }
      .stat-icon { width: 32px; height: 32px; }
      .stat-note { display: none; }
    }
    @media (max-width: 720px) {
      .landing-nav { width: calc(100% - 36px); min-height: 70px; }
      .landing-nav-links { display: none; }
      .landing-nav-actions { gap: 11px; }
      .landing-nav .button { min-height: 35px; padding: 0 10px; font-size: 10px; }
      .landing-hero { width: calc(100% - 36px); min-height: auto; grid-template-columns: 1fr; gap: 22px; padding: 56px 0 48px; }
      .landing-copy h1 { max-width: 590px; font-size: clamp(42px, 10vw, 61px); letter-spacing: -2.6px; }
      .landing-copy > p { font-size: 13px; }
      .landing-art { min-height: 390px; margin: 0 auto; width: min(100%, 560px); }
      .landing-trip-card { right: 0; bottom: 18px; }
      .landing-section { padding: 61px 18px; }
      .landing-steps { grid-template-columns: 1fr; }
      .landing-step { min-height: 0; }
      .landing-step-icon { margin-bottom: 14px; }
      .landing-feature-section { padding-top: 0; }
      .landing-features { grid-template-columns: 1fr; }
      .landing-cta-inner { align-items: flex-start; flex-direction: column; }
      .landing-footer { flex-wrap: wrap; }
      .app { display: block; padding-bottom: 68px; }
      .sidebar { position: fixed; z-index: 4; right: 0; bottom: 0; left: 0; width: 100%; height: 62px; padding: 5px 12px; border-top: 1px solid var(--line); border-right: 0; }
      .brand, .nav-label, .side-bottom { display: none; }
      .nav-list { height: 100%; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 3px; }
      .nav-item { justify-content: center; flex-direction: column; gap: 2px; padding: 4px 1px; border-radius: 8px; font-size: 9px; line-height: 1.1; text-align: center; }
      .nav-icon { font-size: 16px; }
      .main { width: 100%; padding: 17px 16px 30px; }
      .topbar { margin-bottom: 23px; }
      .mobile-brand { display: flex; align-items: center; gap: 7px; font: 800 16px "Manrope", sans-serif; }
      .mobile-brand .brand-mark { width: 25px; height: 25px; border-radius: 8px; font-size: 15px; }
      .crumb { display: none; }
      .today { font-size: 10px; }
      .icon-button { width: 32px; height: 32px; }
      .page-heading { align-items: start; }
      .page-heading h1 { font-size: 24px; }
      .hero { min-height: 218px; padding: 24px; background-position: 58% center; }
      .hero::after { right: -20%; }
      .wonder-panorama .wonder-caption { display: none; }
      .hero h2 { font-size: 29px; }
      .stats { gap: 8px; }
      .stat-card { min-height: 75px; gap: 8px; padding: 11px 9px; }
      .stat-icon { width: 31px; height: 31px; font-size: 15px; }
      .stat-label { font-size: 9px; }
      .stat-value { font-size: 14px; }
      .stat-note { display: none; }
      .content-grid { grid-template-columns: 1fr; }
      .content-grid .stack { grid-template-columns: 1fr 1fr; }
      .packing-layout { gap: 10px; }
      .stay-meal-grid { grid-template-columns: 1fr; }
      .setup-grid, .plan-cards { grid-template-columns: 1fr; }
    }
    @media (max-width: 430px) {
      .landing-nav { width: calc(100% - 28px); }
      .landing-brand { font-size: 17px; }
      .landing-brand .brand-mark { width: 30px; height: 30px; }
      .landing-nav-actions { gap: 8px; }
      .landing-signin { font-size: 10px; }
      .landing-hero { width: calc(100% - 32px); padding-top: 42px; }
      .landing-copy h1 { font-size: 42px; }
      .landing-actions { align-items: flex-start; flex-direction: column; }
      .landing-art { min-height: 320px; }
      .landing-trip-card { width: min(300px, 88%); right: -2px; bottom: 10px; padding: 15px; }
      .landing-stop { grid-template-columns: 43px 13px 1fr; }
      .landing-trust { justify-content: flex-start; gap: 14px 22px; font-size: 9px; }
      .landing-footer { padding-right: 16px; padding-left: 16px; }
      .today { display: none; }
      .hero { min-height: 210px; padding: 20px; }
      .hero-footer { gap: 10px; }
      .hero-footer .button { padding: 0 10px; }
      .stats { grid-template-columns: repeat(3, minmax(0, 1fr)); }
      .stat-card { display: block; }
      .stat-icon { margin-bottom: 7px; }
      .content-grid .stack { grid-template-columns: 1fr; }
      .packing-layout { grid-template-columns: 1fr; }
      .budget-summary { gap: 7px; }
      .budget-stat { padding: 11px 8px; }
      .budget-stat strong { font-size: 14px; }
      .budget-stat span { font-size: 9px; }
      .view-intro { align-items: start; }
      .view-intro h2 { font-size: 20px; }
      .assistant-messages { max-height: 54vh; padding: 13px; }
      .assistant-quick { padding-right: 13px; padding-left: 13px; }
      .assistant-form { padding: 12px 13px; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { scroll-behavior: auto !important; transition-duration: .01ms !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; }
    }
  </style>
</head>
<body class="landing-mode">
  <section class="landing-screen" id="landing-screen">
    <header class="landing-nav">
      <a class="landing-brand" href="/" aria-label="Wayfarer home"><span class="brand-mark">↗</span> wayfarer</a>
      <nav class="landing-nav-links" aria-label="Main navigation">
        <a href="#how-it-works">How it works</a>
        <a href="#features">What you can plan</a>
      </nav>
      <div class="landing-nav-actions">
        <button class="landing-signin" type="button" data-auth-action="signin">Sign in</button>
        <button class="button button-primary button-small" type="button" data-auth-action="register">Start planning</button>
      </div>
    </header>
    <main>
      <section class="landing-hero" aria-labelledby="landing-title">
        <div class="landing-copy">
          <span class="landing-eyebrow">A little more wonder in every getaway</span>
          <h1 id="landing-title">Your next trip, <span>beautifully</span> thought through.</h1>
          <p>Turn the places you dream about into a day-by-day plan—with named spots to visit, suggested times, and room for your own pace.</p>
          <div class="landing-actions">
            <button class="button button-primary" type="button" data-auth-action="register">Plan your first trip <span aria-hidden="true">→</span></button>
            <a class="landing-text-link" href="#how-it-works">See how it works <span aria-hidden="true">↓</span></a>
          </div>
          <div class="landing-note"><span aria-hidden="true">✦</span> Your itinerary stays private to your account.</div>
        </div>
        <div class="landing-art" aria-label="A sample Kyoto itinerary beside a soft pastel landscape">
          <svg class="landing-landscape" viewBox="0 0 640 460" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
            <circle cx="460" cy="106" r="52" fill="#F6E8C9"/>
            <path d="M0 248C91 202 154 235 220 205C298 169 339 209 405 177C482 140 563 180 640 138V460H0V248Z" fill="#C5D8CC"/>
            <path d="M0 282C91 231 165 274 252 231C336 190 405 242 467 212C540 177 590 212 640 185V460H0V282Z" fill="#94B19A"/>
            <path d="M0 326C85 289 161 310 242 285C325 260 400 302 476 274C539 251 585 266 640 244V460H0V326Z" fill="#78957D"/>
            <path d="M0 363C92 338 170 350 257 325C350 299 433 342 509 315C572 293 607 310 640 296V460H0V363Z" fill="#66816D"/>
            <path d="M166 300H235V386H166V300Z" fill="#D9BCA5"/>
            <path d="M154 294L200 264L247 294H154Z" fill="#8A6556"/>
            <path d="M177 275L200 250L224 275H177Z" fill="#A87965"/>
            <path d="M185 328H198V351H185V328Z" fill="#8A6556"/>
            <path d="M205 328H218V351H205V328Z" fill="#8A6556"/>
            <path d="M189 368V386" stroke="#8A6556" stroke-width="4"/>
            <path d="M86 350C99 332 118 332 131 350V390H86V350Z" fill="#496C55"/>
            <path d="M75 354C83 335 105 326 130 339C141 345 148 360 150 371H75V354Z" fill="#587A60"/>
            <path d="M524 296C538 271 559 270 575 294V350H524V296Z" fill="#54745C"/>
            <path d="M510 304C522 279 545 267 568 282C583 291 590 306 594 321H510V304Z" fill="#69866C"/>
            <path d="M0 407C122 382 211 418 323 393C441 366 527 407 640 376V460H0V407Z" fill="#526F59"/>
            <path d="M0 430C135 410 219 442 346 416C455 393 546 426 640 400" stroke="#E7E4D2" stroke-opacity=".6" stroke-width="3"/>
            <path d="M60 224C117 206 151 208 192 221M373 153C426 136 470 142 516 157" stroke="#fff" stroke-opacity=".42" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <article class="landing-trip-card">
            <div class="landing-trip-top"><span>A SAMPLE DAY IN KYOTO</span><strong>DAY 2</strong></div>
            <h2>Kyoto, Japan</h2>
            <p>A thoughtful rhythm, with time to explore</p>
            <div class="landing-stop"><time>9:00 AM</time><i aria-hidden="true"></i><strong>Fushimi Inari Shrine</strong></div>
            <div class="landing-stop"><time>12:30 PM</time><i aria-hidden="true"></i><strong>Lunch near Nishiki Market</strong></div>
            <div class="landing-stop"><time>3:00 PM</time><i aria-hidden="true"></i><strong>Wander through Gion</strong></div>
          </article>
        </div>
      </section>
      <div class="landing-trust" aria-label="Wayfarer highlights">
        <span><b aria-hidden="true">✓</b> Place-by-place itineraries</span>
        <span><b aria-hidden="true">◷</b> Suggested daily timing</span>
        <span><b aria-hidden="true">♡</b> Plans saved to your account</span>
      </div>
      <section class="landing-section" id="how-it-works" aria-labelledby="how-title">
        <div class="landing-section-inner">
          <div class="landing-section-heading">
            <span>From daydream to departure</span>
            <h2 id="how-title">A calmer way to plan the good stuff.</h2>
            <p>Start with the details that matter to your group. Wayfarer turns them into a useful first draft you can make your own.</p>
          </div>
          <div class="landing-steps">
            <article class="landing-step"><div class="landing-step-icon" aria-hidden="true">⌖</div><h3>Tell us what you have in mind</h3><p>Choose your destination, dates, group size, interests, and the kind of trip you want.</p></article>
            <article class="landing-step"><div class="landing-step-icon" aria-hidden="true">✦</div><h3>Explore two travel rhythms</h3><p>Compare a gentler outline with a fuller one, including suggested places and times for each day.</p></article>
            <article class="landing-step"><div class="landing-step-icon" aria-hidden="true">↗</div><h3>Make it yours</h3><p>Save your choice, adjust the itinerary, and keep trip details together in your private account.</p></article>
          </div>
        </div>
      </section>
      <section class="landing-section landing-feature-section" id="features" aria-labelledby="features-title">
        <div class="landing-section-inner">
          <div class="landing-section-heading">
            <span>Everything in its place</span>
            <h2 id="features-title">A helpful travel companion, from first idea to final list.</h2>
          </div>
          <div class="landing-features">
            <article class="landing-feature"><span class="landing-feature-check" aria-hidden="true">✓</span><div><strong>Know what each day holds</strong><p>See named places to visit, suggested start times, and map and photo links.</p></div></article>
            <article class="landing-feature"><span class="landing-feature-check" aria-hidden="true">✓</span><div><strong>Keep the practical details close</strong><p>Track travel notes, stays, meals, packing, and your trip budget in one place.</p></div></article>
            <article class="landing-feature"><span class="landing-feature-check" aria-hidden="true">✓</span><div><strong>Travel at your own pace</strong><p>Choose a lighter or fuller outline, then edit stops and timing as plans take shape.</p></div></article>
            <article class="landing-feature"><span class="landing-feature-check" aria-hidden="true">✓</span><div><strong>Plan with a little peace of mind</strong><p>Your itinerary belongs to your account. Suggestions are a starting point, not live bookings.</p></div></article>
          </div>
        </div>
      </section>
      <section class="landing-cta" aria-labelledby="landing-cta-title">
        <div class="landing-cta-inner">
          <div><h2 id="landing-cta-title">Your next story starts here.</h2><p>Bring your trip ideas together and start shaping the days ahead.</p></div>
          <button class="button button-primary" type="button" data-auth-action="register">Start planning for free <span aria-hidden="true">→</span></button>
        </div>
      </section>
    </main>
    <footer class="landing-footer"><span>© Wayfarer · Thoughtful plans for wherever you’re going.</span><button class="landing-signin" type="button" data-auth-action="signin">Already have an account? Sign in</button></footer>
  </section>
  <section class="auth-screen" id="auth-screen">
    <div class="auth-card">
      <div class="brand"><span class="brand-mark">↗</span> wayfarer</div>
      <h1 id="auth-title">Welcome back</h1>
      <p id="auth-subtitle">Sign in to pick up where your next adventure left off.</p>
      <form id="auth-form">
        <div class="form-field"><label class="form-label" for="auth-email">Email address</label><input class="form-control" id="auth-email" name="email" type="email" autocomplete="email" maxlength="254" required></div>
        <div class="form-field"><label class="form-label" for="auth-password">Password</label><input class="form-control" id="auth-password" name="password" type="password" autocomplete="current-password" minlength="10" maxlength="128" required></div>
        <p class="auth-error" id="auth-error" role="alert" hidden></p>
        <button class="button button-primary" id="auth-submit" type="submit" style="width:100%">Sign in</button>
      </form>
      <button class="auth-switch" id="auth-switch" type="button">New here? Create an account</button>
      <p class="auth-footnote">Your trip plans are private to your account and saved securely for your next sign-in.</p>
    </div>
  </section>
  <section class="setup-screen" id="setup-screen">
    <div class="setup-shell">
      <div class="brand setup-brand"><span class="brand-mark">↗</span> wayfarer</div>
      <section class="setup-panel" id="setup-details">
        <span class="eyebrow" style="color:#56715f;border-color:#e4ebe4;background:#f4f7f3">STEP 1 OF 2</span>
        <h1>Tell us about your trip</h1>
        <p>These details help us prepare two time-based itineraries with suggested places to visit. Your choices stay private to your account.</p>
        <form id="setup-form">
          <div class="setup-grid">
            <div class="form-field"><label class="form-label" for="setup-origin">Where are you starting?</label><input class="form-control" id="setup-origin" name="origin" maxlength="160" placeholder="City or airport" required></div>
            <div class="form-field"><label class="form-label" for="setup-destination">Where would you like to go?</label><input class="form-control" id="setup-destination" name="destination" maxlength="160" placeholder="City (best for place suggestions)" required></div>
            <div class="form-field"><label class="form-label" for="setup-start">First day of the trip</label><input class="form-control" type="date" id="setup-start" name="start" required></div>
            <div class="form-field"><label class="form-label" for="setup-days">Number of days</label><input class="form-control" type="number" id="setup-days" name="days" min="1" max="30" value="5" required></div>
            <div class="form-field"><label class="form-label" for="setup-budget">Total trip budget for everyone</label><input class="form-control" type="number" id="setup-budget" name="budget" min="0" max="1000000000" step="1" placeholder="Your overall target" required></div>
            <div class="form-field"><label class="form-label" for="setup-currency">Budget currency</label><select class="form-control" id="setup-currency" name="currency"><option value="INR" selected>INR — Indian Rupee</option><option value="USD">USD — US Dollar</option><option value="EUR">EUR — Euro</option><option value="GBP">GBP — Pound Sterling</option></select></div>
            <div class="form-field"><label class="form-label" for="setup-transport">Preferred transportation</label><select class="form-control" id="setup-transport" name="transportation" required><option value="">Choose one</option><option>Flight</option><option>Train</option><option>Bus</option><option>Car / road trip</option><option>Mixed / not sure yet</option></select></div>
            <div class="form-field"><label class="form-label" for="setup-members">Number of travelers</label><input class="form-control" type="number" id="setup-members" name="travelers" min="1" max="30" value="1" required></div>
            <div class="form-field"><label class="form-label" for="setup-hotel">Accommodation style</label><select class="form-control" id="setup-hotel" name="hotelPreference" required><option>Budget / hostel</option><option selected>Comfort / mid-range</option><option>Apartment / family stay</option><option>Premium / luxury</option><option>Near public transport</option></select></div>
            <div class="form-field"><label class="form-label" for="setup-food">Food preference</label><select class="form-control" id="setup-food" name="foodPreference" required><option>No restrictions</option><option>Local cuisine</option><option>Vegetarian</option><option>Vegan</option><option>Halal</option><option>Food allergies / other needs</option></select></div>
          </div>
          <fieldset class="setup-choice"><legend>Age groups (select all that apply)</legend><div class="setup-options">
            <label class="setup-option"><input type="checkbox" name="ageCategories" value="Adults 18-64" checked> Adults (18–64)</label>
            <label class="setup-option"><input type="checkbox" name="ageCategories" value="Children under 13"> Children (under 13)</label>
            <label class="setup-option"><input type="checkbox" name="ageCategories" value="Teens 13-17"> Teens (13–17)</label>
            <label class="setup-option"><input type="checkbox" name="ageCategories" value="Seniors 65+"> Seniors (65+)</label>
          </div></fieldset>
          <fieldset class="setup-choice"><legend>What sounds enjoyable? (select any)</legend><div class="setup-options">
            <label class="setup-option"><input type="checkbox" name="interests" value="Culture & landmarks" checked> Culture & landmarks</label>
            <label class="setup-option"><input type="checkbox" name="interests" value="Nature & outdoors"> Nature & outdoors</label>
            <label class="setup-option"><input type="checkbox" name="interests" value="Food & markets" checked> Food & markets</label>
            <label class="setup-option"><input type="checkbox" name="interests" value="History"> History</label>
            <label class="setup-option"><input type="checkbox" name="interests" value="Shopping"> Shopping</label>
            <label class="setup-option"><input type="checkbox" name="interests" value="Rest & wellness"> Rest & wellness</label>
          </div></fieldset>
          <div class="form-field"><label class="form-label" for="setup-notes">Anything else we should consider?</label><textarea class="form-control" id="setup-notes" name="notes" maxlength="1000" rows="3" placeholder="Accessibility, pace, dietary needs, important occasions…"></textarea></div>
          <p class="setup-error" id="setup-error" role="alert" hidden></p>
          <button class="button button-primary" type="submit">Create two plan ideas &nbsp;→</button>
        </form>
      </section>
      <section class="setup-panel" id="plan-choice" hidden>
        <span class="eyebrow" style="color:#56715f;border-color:#e4ebe4;background:#f4f7f3">STEP 2 OF 2</span>
        <h1>Choose your travel rhythm</h1>
        <p>Both drafts include suggested places and start times. Pick one to create your private itinerary; you can adjust it later.</p>
        <div class="plan-cards" id="plan-options"></div>
        <p class="plan-warning">Named attractions are curated for supported destinations; other destinations get general ideas. Start times are suggestions, not live opening-hour data. Confirm locations, travel times, prices, and availability with providers. Photo and map links open Google in a new tab and include only the selected place and destination in the search.</p>
        <button class="auth-switch" id="back-to-setup" type="button">← Edit trip details</button>
      </section>
    </div>
  </section>
  <div class="app">
    <aside class="sidebar">
      <div class="brand"><span class="brand-mark">↗</span> wayfarer</div>
      <p class="nav-label">YOUR TRIP</p>
      <nav class="nav-list" aria-label="Trip sections">
        <button class="nav-item active" data-view="overview"><span class="nav-icon">⌂</span>Overview</button>
        <button class="nav-item" data-view="itinerary"><span class="nav-icon">◷</span>Itinerary</button>
        <button class="nav-item" data-view="stay"><span class="nav-icon">⌂</span>Stay & meals</button>
        <button class="nav-item" data-view="packing"><span class="nav-icon">☑</span>Packing list</button>
        <button class="nav-item" data-view="budget"><span class="nav-icon">＄</span>Budget</button>
        <button class="nav-item" data-view="assistant"><span class="nav-icon">✦</span>Assistant</button>
      </nav>
      <div class="side-bottom">
        <div class="help-card"><span class="help-icon">🌿</span><strong>Good trips start here</strong><p>All the little details, in one lovely place. Your plans save automatically.</p></div>
        <div class="profile"><div class="avatar" id="profile-avatar">A</div><div class="profile-copy"><strong id="profile-email">Your account</strong><span id="profile-mode">Private trip</span></div><span style="color:#909a92">⌄</span></div>
      </div>
    </aside>
    <main class="main">
      <header class="topbar">
        <div class="crumb">MY TRIPS <span>/</span> <b id="crumb-view">OVERVIEW</b></div>
        <div class="mobile-brand"><span class="brand-mark">↗</span> wayfarer</div>
        <div class="top-actions"><span class="today" id="today-label"></span><button class="icon-button" id="enable-reminders" type="button" aria-label="Enable browser reminders" title="Enable browser reminders" hidden>🔔</button><button class="button button-outline button-small" id="sign-out" hidden>Sign out</button><button class="icon-button" id="edit-trip-top" aria-label="Edit trip details" title="Edit trip details">✎</button></div>
      </header>
      <section id="overview-view" class="trip-view active">
        <div class="page-heading"><div><h1>Good morning, <span id="first-name">traveler</span> <span aria-hidden="true">☀️</span></h1><p class="subheading">A little planning today, a lot of memories tomorrow.</p></div><button class="button button-outline" id="edit-trip">✎ &nbsp;Edit trip</button></div>
        <section class="hero" aria-label="Featured trip" data-wonder="">
          <svg class="wonder-panorama" viewBox="0 0 1400 300" preserveAspectRatio="none" aria-hidden="true">
            <circle cx="1065" cy="83" r="44" fill="rgba(255,244,218,.12)"></circle>
            <path d="M0 249 Q90 219 170 243 T340 236 T510 246 T690 232 T865 247 T1045 229 T1230 244 T1400 230 V300 H0 Z" fill="rgba(10,25,24,.25)"></path>
            <g class="wonder-figure" data-wonder="great-wall" transform="translate(0 0)">
              <path d="M12 232 L12 212 H31 V200 H46 V211 H64 L79 194 H94 V204 H112 L128 187 H144 V198 H162 L178 179 H194 V232 Z"></path>
              <path d="M18 212 L31 200 L45 212 M78 194 L91 182 L104 194 M128 187 L141 174 L154 187 M174 179 L187 166 L198 179" fill="none" stroke-width="5"></path>
              <text class="wonder-caption" x="106" y="277">GREAT WALL</text>
            </g>
            <g class="wonder-figure" data-wonder="petra" transform="translate(200 0)">
              <path d="M18 233 V190 H38 V178 H58 V190 H79 V233 Z"></path>
              <path d="M27 180 L49 160 L71 180 Z"></path>
              <path d="M32 193 V222 M43 190 V222 M55 190 V222 M67 193 V222 M28 224 H72" fill="none" stroke-width="3"></path>
              <path d="M44 233 V213 Q49 204 54 213 V233" fill="rgba(30,28,25,.45)" stroke-width="2"></path>
              <text class="wonder-caption" x="49" y="277">PETRA</text>
            </g>
            <g class="wonder-figure" data-wonder="colosseum" transform="translate(400 0)">
              <path d="M10 232 V190 Q100 151 190 190 V232 Z"></path>
              <path d="M18 193 Q100 162 182 193 M14 208 Q100 177 186 208 M11 222 Q100 191 189 222" fill="none" stroke-width="4"></path>
              <path d="M30 199 V216 M52 191 V209 M74 186 V205 M96 184 V203 M118 186 V205 M140 191 V209 M162 199 V216" fill="none" stroke="rgba(52,36,29,.72)" stroke-width="5"></path>
              <text class="wonder-caption" x="100" y="277">COLOSSEUM</text>
            </g>
            <g class="wonder-figure" data-wonder="chichen-itza" transform="translate(600 0)">
              <path d="M18 233 H182 V222 H164 V210 H146 V198 H128 V186 H110 V174 H90 V186 H72 V198 H54 V210 H36 V222 H18 Z"></path>
              <path d="M85 173 V157 H115 V173 M100 155 V143 M25 232 L100 184 L175 232 M40 220 H160 M58 208 H142 M76 196 H124 M91 184 H109" fill="none" stroke-width="3"></path>
              <text class="wonder-caption" x="100" y="277">CHICHEN ITZA</text>
            </g>
            <g class="wonder-figure" data-wonder="machu-picchu" transform="translate(800 0)">
              <path d="M3 233 L38 188 L62 211 L99 153 L135 211 L160 184 L198 233 Z"></path>
              <path d="M25 220 H177 M38 210 H161 M52 200 H145 M64 191 H131 M82 220 V204 H96 V220 M103 220 V198 H119 V220 M127 220 V207 H140 V220" fill="none" stroke-width="3"></path>
              <text class="wonder-caption" x="100" y="277">MACHU PICCHU</text>
            </g>
            <g class="wonder-figure" data-wonder="taj-mahal" transform="translate(1000 0)">
              <path d="M25 232 V193 H65 V184 Q65 157 100 149 Q135 157 135 184 V193 H175 V232 Z"></path>
              <path d="M12 232 V169 H27 V232 M173 232 V169 H188 V232 M86 232 V207 Q100 193 114 207 V232 M99 149 V138 M19 169 L19 160 L26 169 M180 169 L180 160 L187 169" fill="none" stroke-width="4"></path>
              <path d="M64 193 H136 M73 183 Q100 139 127 183" fill="none" stroke-width="3"></path>
              <text class="wonder-caption" x="100" y="277">TAJ MAHAL</text>
            </g>
            <g class="wonder-figure" data-wonder="christ-redeemer" transform="translate(1200 0)">
              <path d="M0 233 L36 201 L65 214 L100 183 L137 214 L165 198 L200 233 Z"></path>
              <path d="M100 178 V218 M72 188 H128 M78 183 L72 188 L78 193 M122 183 L128 188 L122 193 M94 176 Q100 168 106 176" fill="none" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"></path>
              <text class="wonder-caption" x="100" y="277">CHRIST THE REDEEMER</text>
            </g>
          </svg>
          <div class="hero-content">
            <span class="eyebrow">✦ &nbsp;YOUR NEXT ADVENTURE <span class="theme-label" id="hero-theme">WORLD</span></span>
            <h2 id="hero-destination"></h2>
            <p class="hero-meta" id="hero-meta"></p>
            <div class="hero-footer"><button class="button button-light" id="view-itinerary">Explore itinerary &nbsp;→</button><div class="travelers" aria-label="Travelers"><span class="traveler">A</span><span class="traveler">J</span><span class="traveler">M</span><span class="traveler-label" id="traveler-label"></span></div></div>
          </div>
        </section>
        <section class="stats" aria-label="Trip summary">
          <div class="stat-card"><div class="stat-icon">✈</div><div><div class="stat-label">Days to go</div><div class="stat-value" id="days-to-go"></div></div><span class="stat-note">It's getting close</span></div>
          <div class="stat-card"><div class="stat-icon">◷</div><div><div class="stat-label">Trip length</div><div class="stat-value" id="trip-length"></div></div></div>
          <div class="stat-card"><div class="stat-icon">◎</div><div><div class="stat-label">Budget left</div><div class="stat-value" id="budget-left"></div></div><span class="stat-note">Looking good</span></div>
        </section>
        <div class="content-grid">
          <div class="stack">
            <section class="card">
              <div class="card-heading"><h3>A little look ahead</h3><button class="text-link" data-go="itinerary">Full itinerary &nbsp;→</button></div>
              <div id="overview-itinerary"></div>
            </section>
            <section class="trip-detail-card">
              <div class="card-heading"><h3>Getting there & back</h3><button class="text-link" id="edit-journey">Edit trip details</button></div>
              <div class="journey" id="journey-preview"></div>
            </section>
          </div>
          <div class="stack">
            <section class="card">
              <div class="card-heading"><h3>Ready when you are</h3><button class="text-link" data-go="packing">View list &nbsp;→</button></div>
              <div class="packing-preview" id="packing-preview"></div>
              <div class="progress"><div class="progress-fill" id="packing-progress"></div></div>
              <div class="progress-copy"><span id="packing-count"></span><span>packed</span></div>
            </section>
            <section class="card">
              <div class="card-heading"><h3>Your trip budget</h3><button class="text-link" data-go="budget">Details &nbsp;→</button></div>
              <div class="budget-row"><strong id="budget-spent"></strong><span id="budget-total"></span></div>
              <div class="budget-bar" id="budget-bar"></div>
              <div class="budget-foot"><span id="budget-remaining-label"></span><span>left to enjoy</span></div>
            </section>
          </div>
        </div>
        <p class="footer-note" id="footer-note">Made for the joy of getting there. Your private plans are saved to your account.</p>
      </section>
      <section id="itinerary-view" class="trip-view">
        <div class="view-intro"><div><h2>Your itinerary</h2><p>Reminders appear 10 minutes before scheduled visits while this page is open. Times use your device's local timezone.</p></div><button class="button button-primary button-small" id="add-activity">＋ Add activity</button></div>
        <div class="day-tabs" id="day-tabs"></div>
        <section class="card itinerary-card"><div class="card-heading"><h3 id="itinerary-day-title"></h3><span class="subheading" id="itinerary-day-subtitle"></span></div><div id="day-activities"></div></section>
        <div style="margin-top:16px" class="trip-detail-card"><div class="card-heading"><h3>Departure & return</h3><button class="text-link" id="edit-journey-2">Edit trip details</button></div><div class="journey" id="journey-detail"></div></div>
      </section>
      <section id="packing-view" class="trip-view">
        <div class="view-intro"><div><h2>Packing list</h2><p>Bring what you need, leave a little room for the unexpected.</p></div><span class="subheading" id="packing-summary"></span></div>
        <div class="packing-layout" id="packing-groups"></div>
        <form class="add-pack-row" id="add-pack-form"><input class="form-control" id="new-pack-item" placeholder="Add something to your list…" aria-label="New packing list item"><button class="button button-primary button-small" type="submit">＋ Add</button></form>
      </section>
      <section id="budget-view" class="trip-view">
        <div class="view-intro"><div><h2>Trip budget</h2><p>A clear picture of spending, so you can enjoy the little things.</p></div><button class="button button-primary button-small" id="add-expense">＋ Add expense</button></div>
        <div class="budget-summary" id="budget-summary"></div>
        <section class="card"><div class="card-heading"><h3>Recent expenses</h3><button class="text-link" id="edit-budget">Edit total budget</button></div><div id="expense-list"></div></section>
      </section>
      <section id="stay-view" class="trip-view">
        <div class="view-intro"><div><h2>Stay & meals</h2><p>Keep accommodation, reservations, and the details you'll need close at hand.</p></div></div>
        <div class="stay-meal-grid">
          <section class="card"><div class="card-heading"><h3>Places to stay</h3><button class="button button-primary button-small" id="add-stay">＋ Add stay</button></div><div id="stays-list"></div></section>
          <section class="card"><div class="card-heading"><h3>Meals & reservations</h3><button class="button button-primary button-small" id="add-meal">＋ Add meal</button></div><div id="meals-list"></div></section>
          <section class="card"><div class="card-heading"><h3>Transport & trip notes</h3><button class="text-link" id="edit-trip-stay">Edit trip details</button></div><div id="trip-notes"></div></section>
        </div>
      </section>
      <section id="assistant-view" class="trip-view">
        <div class="view-intro"><div><h2>Your trip assistant</h2><p>Ask a question about this trip and get a quick answer from your saved plan.</p></div></div>
        <section class="assistant-shell">
          <div class="assistant-note">Private helper · uses this account's trip details only. It doesn't make bookings or send your plans to external services.</div>
          <div class="assistant-messages" id="assistant-messages" aria-live="polite"><div class="assistant-message">Hi! I can help with your dates, travel details, budget, stays, meals, itinerary, and packing. What would you like to know?</div></div>
          <div class="assistant-quick"><button type="button" data-prompt="Summarize my trip">Trip summary</button><button type="button" data-prompt="What's my budget left?">Budget left</button><button type="button" data-prompt="Where are we staying?">Where we're staying</button><button type="button" data-prompt="What meals are planned?">Planned meals</button></div>
          <form class="assistant-form" id="assistant-form"><input class="form-control" id="assistant-question" maxlength="400" placeholder="Ask about your trip…" aria-label="Ask the trip assistant" required><button class="button button-primary button-small" type="submit">Ask</button></form>
        </section>
      </section>
    </main>
  </div>
  <dialog id="modal"><div class="modal-head"><h2 id="modal-title"></h2><button class="modal-close" id="modal-close" aria-label="Close">×</button></div><div class="modal-body" id="modal-body"></div></dialog>
  <div class="toast" id="toast" role="status" aria-live="polite"></div>
  <script>
    const seed = {
      trip: {
        origin: "New York", destination: "Kyoto, Japan", start: "2027-04-18", end: "2027-04-25",
        days: 8, travelers: 3, budget: 3200, departure: "JFK · 8:40 PM", return: "KIX · 5:15 PM",
        notes: "Allow extra time for local transit and keep one afternoon flexible.",
        currency: "USD", transportation: "Flight", hotelPreference: "Comfort / mid-range",
        foodPreference: "Local cuisine", ageCategories: ["Adults 18-64"], interests: ["Culture & landmarks", "Food & markets"], selectedPlan: ""
      },
      activities: [
        { date: "2027-04-19", time: "9:00 AM", title: "Coffee & a slow morning", place: "Weekenders Coffee · Higashiyama", kind: "Food" },
        { date: "2027-04-19", time: "11:30 AM", title: "Wander the Philosopher's Path", place: "Sakyo Ward · Allow 2 hours", kind: "Explore" },
        { date: "2027-04-19", time: "3:00 PM", title: "Temple visit at Ginkaku-ji", place: "Silver Pavilion · Entry ¥500", kind: "Culture" },
        { date: "2027-04-20", time: "10:00 AM", title: "Walk through the red gates", place: "Fushimi Inari Taisha", kind: "Explore" },
        { date: "2027-04-20", time: "1:30 PM", title: "Lunch at Nishiki Market", place: "Downtown Kyoto", kind: "Food" },
        { date: "2027-04-21", time: "9:30 AM", title: "Bamboo grove at first light", place: "Arashiyama · West Kyoto", kind: "Explore" }
      ],
      packing: [
        { text: "Passport & travel documents", group: "Essentials", done: true },
        { text: "Travel insurance details", group: "Essentials", done: true },
        { text: "Portable charger", group: "Essentials", done: false },
        { text: "Daily medication", group: "Essentials", done: false },
        { text: "Comfortable walking shoes", group: "Clothing", done: true },
        { text: "Light rain jacket", group: "Clothing", done: false },
        { text: "A few layers for evenings", group: "Clothing", done: false },
        { text: "Day bag", group: "Clothing", done: false },
        { text: "Phone & charging cable", group: "Tech", done: true },
        { text: "Universal travel adapter", group: "Tech", done: false },
        { text: "Headphones", group: "Tech", done: false },
        { text: "Download offline maps", group: "Tech", done: false }
      ],
      expenses: [
        { title: "Hotel deposit", category: "Stay", amount: 420 },
        { title: "Flight tickets", category: "Transport", amount: 680 },
        { title: "Ghibli Museum tickets", category: "Activities", amount: 54 },
        { title: "Pocket Wi-Fi", category: "Other", amount: 38 }
      ],
      stays: [],
      meals: []
    };
    let data = structuredClone(seed);
    let currentUser = null;
    let lastRevision = "0";
    let registerMode = false;
    let syncTimer = null;
    let reminderTimer = null;
    let selectedDay = "";
    let pendingPlans = [];
    let toastTimer;
    const remindedActivities = new Set();
    const reminderLeadTimeMs = 10 * 60 * 1000;
    const $ = (selector, root = document) => root.querySelector(selector);
    const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
    const api = async (path, method = "GET", payload) => {
      const options = { method, credentials: "same-origin", headers: {} };
      if (payload !== undefined) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(payload);
      }
      const response = await fetch(path, options);
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || `Request failed (${response.status})`);
      return result;
    };
    const safe = (value) => String(value).replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char]));
    const destinationThemes = [
      { id: "great-wall", label: "GREAT WALL OF CHINA", wonder: "great-wall", places: ["great wall", "china", "beijing"] },
      { id: "petra", label: "PETRA", wonder: "petra", places: ["petra", "jordan", "wadi musa"] },
      { id: "colosseum", label: "COLOSSEUM", wonder: "colosseum", places: ["colosseum", "rome", "italy"] },
      { id: "chichen-itza", label: "CHICHEN ITZA", wonder: "chichen-itza", places: ["chichen itza", "yucatan", "mexico"] },
      { id: "machu-picchu", label: "MACHU PICCHU", wonder: "machu-picchu", places: ["machu picchu", "cusco", "peru"] },
      { id: "taj-mahal", label: "TAJ MAHAL", wonder: "taj-mahal", places: ["taj mahal", "agra", "india"] },
      { id: "christ-redeemer", label: "CHRIST THE REDEEMER", wonder: "christ-redeemer", places: ["christ the redeemer", "rio de janeiro", "rio", "brazil"] },
      { id: "japan", label: "JAPAN & EAST ASIA", places: ["japan", "tokyo", "kyoto", "osaka", "hokkaido", "south korea", "seoul", "taiwan"] },
      { id: "europe", label: "EUROPE", places: ["europe", "france", "paris", "spain", "barcelona", "greece", "athens", "portugal", "london", "united kingdom", "uk", "ireland", "germany", "netherlands", "amsterdam", "austria"] },
      { id: "tropical", label: "TROPICAL COAST", places: ["maldives", "bali", "thailand", "phuket", "fiji", "hawaii", "caribbean", "seychelles", "indonesia", "philippines", "vietnam", "malaysia", "cambodia", "sri lanka", "australia", "sydney", "melbourne"] },
      { id: "alpine", label: "MOUNTAIN & NORTHERN ESCAPE", places: ["nepal", "himalaya", "switzerland", "swiss alps", "alps", "patagonia", "new zealand", "iceland", "reykjavik", "norway", "sweden", "finland", "greenland"] },
      { id: "desert", label: "DESERT SUN", places: ["egypt", "cairo", "morocco", "marrakech", "dubai", "united arab emirates", "sahara", "oman", "saudi arabia", "israel"] },
      { id: "savanna", label: "WILD LANDSCAPES", places: ["africa", "kenya", "tanzania", "serengeti", "south africa", "botswana", "safari"] },
      { id: "forest", label: "FOREST TRAILS", places: ["amazon", "costa rica", "borneo", "congo"] },
      { id: "americas", label: "AMERICAS", places: ["america", "united states", "usa", "canada", "new york", "california", "los angeles", "toronto", "vancouver", "mexico", "peru", "brazil", "argentina", "chile"] },
      { id: "world", label: "WORLDWIDE", places: [] }
    ];
    const getDestinationTheme = (destination) => {
      const place = String(destination || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
      return destinationThemes.find((theme) => theme.places.some((name) => place.includes(name))) || destinationThemes[destinationThemes.length - 1];
    };
    const syncWonderPanorama = () => {
      const hero = $(".hero");
      const panorama = $(".wonder-panorama");
      if (window.matchMedia("(max-width: 720px)").matches) {
        const centers = { "great-wall": 106, petra: 249, colosseum: 500, "chichen-itza": 700, "machu-picchu": 900, "taj-mahal": 1100, "christ-redeemer": 1300 };
        const width = 460;
        const center = centers[hero.dataset.wonder] || 700;
        const left = Math.min(1400 - width, Math.max(0, center - width / 2));
        panorama.setAttribute("viewBox", `${left} 0 ${width} 300`);
      } else {
        const bounds = hero.getBoundingClientRect();
        const ratio = bounds.width && bounds.height ? bounds.width / bounds.height : 1400 / 300;
        const height = Math.max(300, 1400 / ratio);
        panorama.setAttribute("viewBox", `0 ${(300 - height) / 2} 1400 ${height}`);
      }
    };
    const money = (value, currencyOverride) => {
      const currentCurrency = data && data.trip && data.trip.currency;
      const currency = ["INR", "USD", "EUR", "GBP"].includes(currencyOverride || currentCurrency) ? (currencyOverride || currentCurrency) : "USD";
      return new Intl.NumberFormat(currency === "INR" ? "en-IN" : "en-US", { style: "currency", currency, maximumFractionDigits: 0 }).format(value);
    };
    const localDate = (iso) => {
      const [year, month, day] = iso.split("-").map(Number);
      return new Date(year, month - 1, day);
    };
    const addDaysToIso = (iso, days) => {
      const date = localDate(iso);
      date.setDate(date.getDate() + days);
      return [date.getFullYear(), String(date.getMonth() + 1).padStart(2, "0"), String(date.getDate()).padStart(2, "0")].join("-");
    };
    const destinationAttractions = [
      { aliases: ["new york", "nyc"], places: [
        ["Statue of Liberty and Ellis Island", "Liberty Island", "Landmark"],
        ["Central Park", "Manhattan", "Nature"],
        ["The Metropolitan Museum of Art", "Upper East Side", "Museum"],
        ["American Museum of Natural History", "Upper West Side", "Museum"],
        ["9/11 Memorial and Museum", "Lower Manhattan", "History"],
        ["Brooklyn Bridge and DUMBO", "Brooklyn waterfront", "Explore"],
        ["The High Line", "West Side", "Nature"],
        ["Chelsea Market", "Chelsea", "Food"],
        ["Grand Central Terminal", "Midtown Manhattan", "Landmark"],
        ["Times Square", "Midtown Manhattan", "Landmark"]
      ]},
      { aliases: ["paris"], places: [
        ["Eiffel Tower", "Champ de Mars", "Landmark"],
        ["Louvre Museum", "1st arrondissement", "Museum"],
        ["Notre-Dame Cathedral", "Ile de la Cite", "History"],
        ["Musee d'Orsay", "7th arrondissement", "Museum"],
        ["Sainte-Chapelle", "Ile de la Cite", "Culture"],
        ["Arc de Triomphe", "Place Charles de Gaulle", "Landmark"],
        ["Montmartre and Sacre-Coeur", "18th arrondissement", "Culture"],
        ["Luxembourg Gardens", "6th arrondissement", "Nature"],
        ["Seine river cruise", "Seine River", "Explore"],
        ["Marche des Enfants Rouges", "Le Marais", "Food"]
      ]},
      { aliases: ["london"], places: [
        ["Tower of London", "Tower Hill", "History"],
        ["British Museum", "Bloomsbury", "Museum"],
        ["Westminster Abbey", "Westminster", "History"],
        ["National Gallery", "Trafalgar Square", "Museum"],
        ["St Paul's Cathedral", "City of London", "Landmark"],
        ["Hyde Park", "West London", "Nature"],
        ["Borough Market", "Southwark", "Food"],
        ["Tate Modern", "Bankside", "Museum"],
        ["Covent Garden", "West End", "Shopping"],
        ["South Bank walk", "River Thames", "Explore"]
      ]},
      { aliases: ["tokyo"], places: [
        ["Senso-ji Temple", "Asakusa", "History"],
        ["Meiji Jingu Shrine", "Shibuya", "Culture"],
        ["Shibuya Crossing", "Shibuya", "Landmark"],
        ["Shinjuku Gyoen National Garden", "Shinjuku", "Nature"],
        ["Tokyo National Museum", "Ueno Park", "Museum"],
        ["Tsukiji Outer Market", "Tsukiji", "Food"],
        ["teamLab Planets", "Toyosu", "Museum"],
        ["Imperial Palace East Gardens", "Chiyoda", "Nature"],
        ["Tokyo Skytree", "Sumida", "Landmark"],
        ["Ameya-Yokocho Market", "Ueno", "Shopping"]
      ]},
      { aliases: ["kyoto"], places: [
        ["Fushimi Inari Shrine", "Fushimi", "Culture"],
        ["Kiyomizu-dera Temple", "Higashiyama", "History"],
        ["Arashiyama Bamboo Grove", "Arashiyama", "Nature"],
        ["Kinkaku-ji", "Kita Ward", "History"],
        ["Gion district", "Higashiyama", "Culture"],
        ["Nishiki Market", "Central Kyoto", "Food"],
        ["Nijo Castle", "Nakagyo Ward", "History"],
        ["Philosopher's Path", "Sakyo Ward", "Nature"]
      ]},
      { aliases: ["rome"], places: [
        ["Colosseum", "Monti", "History"],
        ["Roman Forum", "Monti", "History"],
        ["Pantheon", "Historic Centre", "Landmark"],
        ["Trevi Fountain", "Trevi district", "Landmark"],
        ["Vatican Museums", "Vatican City", "Museum"],
        ["St Peter's Basilica", "Vatican City", "Culture"],
        ["Piazza Navona", "Historic Centre", "Explore"],
        ["Borghese Gallery and Gardens", "Villa Borghese", "Museum"],
        ["Campo de' Fiori market", "Historic Centre", "Food"]
      ]},
      { aliases: ["dubai"], places: [
        ["Burj Khalifa", "Downtown Dubai", "Landmark"],
        ["Dubai Mall", "Downtown Dubai", "Shopping"],
        ["Dubai Frame", "Zabeel Park", "Landmark"],
        ["Museum of the Future", "Sheikh Zayed Road", "Museum"],
        ["Al Fahidi Historical Neighbourhood", "Bur Dubai", "History"],
        ["Gold Souk", "Deira", "Shopping"],
        ["Dubai Creek abra ride", "Dubai Creek", "Explore"],
        ["Jumeirah Mosque", "Jumeirah", "Culture"],
        ["Spice Souk", "Deira", "Food"]
      ]},
      { aliases: ["singapore"], places: [
        ["Gardens by the Bay", "Marina Bay", "Nature"],
        ["Marina Bay Sands SkyPark", "Marina Bay", "Landmark"],
        ["Merlion Park", "Marina Bay", "Landmark"],
        ["National Gallery Singapore", "Civic District", "Museum"],
        ["Chinatown", "Outram", "Culture"],
        ["Singapore Botanic Gardens", "Tanglin", "Nature"],
        ["Jewel Changi Airport", "Changi", "Shopping"],
        ["Little India", "Rochor", "Culture"],
        ["Lau Pa Sat", "Downtown Core", "Food"],
        ["Sentosa Island", "Sentosa", "Explore"]
      ]},
      { aliases: ["bangkok"], places: [
        ["Grand Palace", "Phra Nakhon", "History"],
        ["Wat Pho", "Phra Nakhon", "Culture"],
        ["Wat Arun", "Thonburi", "Culture"],
        ["Chatuchak Weekend Market", "Chatuchak", "Shopping"],
        ["Jim Thompson House", "Pathum Wan", "Museum"],
        ["Yaowarat Road", "Chinatown", "Food"],
        ["Chao Phraya river boat", "Chao Phraya River", "Explore"],
        ["Lumphini Park", "Pathum Wan", "Nature"],
        ["Erawan Shrine", "Pathum Wan", "Culture"]
      ]},
      { aliases: ["delhi"], places: [
        ["Red Fort", "Old Delhi", "History"],
        ["Qutub Minar", "Mehrauli", "Landmark"],
        ["Humayun's Tomb", "Nizamuddin", "History"],
        ["India Gate", "Central Delhi", "Landmark"],
        ["Lotus Temple", "Kalkaji", "Culture"],
        ["Jama Masjid", "Old Delhi", "Culture"],
        ["Akshardham Temple", "East Delhi", "Culture"],
        ["National Museum", "Central Delhi", "Museum"],
        ["Chandni Chowk", "Old Delhi", "Food"],
        ["Lodhi Garden", "Lodhi Road", "Nature"]
      ]},
      { aliases: ["jaipur"], places: [
        ["Amber Fort", "Amer", "History"],
        ["City Palace", "Pink City", "Museum"],
        ["Hawa Mahal", "Pink City", "Landmark"],
        ["Jantar Mantar", "Pink City", "History"],
        ["Nahargarh Fort", "Aravalli Hills", "Landmark"],
        ["Albert Hall Museum", "Ram Niwas Garden", "Museum"],
        ["Jal Mahal viewpoint", "Man Sagar Lake", "Landmark"],
        ["Bapu Bazaar", "Pink City", "Shopping"],
        ["Galtaji Temple", "Khazana Walo Ka Rasta", "Culture"]
      ]},
      { aliases: ["agra"], places: [
        ["Taj Mahal", "Taj Ganj", "Landmark"],
        ["Agra Fort", "Rakabganj", "History"],
        ["Mehtab Bagh", "Across the Yamuna", "Nature"],
        ["Itimad-ud-Daulah's Tomb", "Moti Bagh", "History"],
        ["Akbar's Tomb", "Sikandra", "History"],
        ["Fatehpur Sikri", "Day trip outside Agra", "History"]
      ]},
      { aliases: ["mumbai", "bombay"], places: [
        ["Gateway of India", "Colaba", "Landmark"],
        ["Chhatrapati Shivaji Maharaj Terminus", "Fort", "History"],
        ["Elephanta Caves", "Elephanta Island", "History"],
        ["Marine Drive", "South Mumbai", "Explore"],
        ["Siddhivinayak Temple", "Prabhadevi", "Culture"],
        ["Haji Ali Dargah", "Worli", "Culture"],
        ["Colaba Causeway", "Colaba", "Shopping"],
        ["Kala Ghoda art district", "Fort", "Culture"],
        ["Sanjay Gandhi National Park", "Borivali", "Nature"]
      ]},
      { aliases: ["goa"], places: [
        ["Basilica of Bom Jesus", "Old Goa", "History"],
        ["Fort Aguada", "Candolim", "History"],
        ["Fontainhas heritage quarter", "Panjim", "Culture"],
        ["Anjuna Flea Market", "Anjuna", "Shopping"],
        ["Dudhsagar Falls", "Mollem", "Nature"],
        ["Colva Beach", "South Goa", "Nature"],
        ["Old Goa churches", "Velha Goa", "Culture"],
        ["Spice plantation visit", "Ponda", "Explore"]
      ]},
      { aliases: ["udaipur"], places: [
        ["City Palace", "Lake Pichola", "History"],
        ["Lake Pichola boat ride", "Old City", "Explore"],
        ["Jagdish Temple", "Old City", "Culture"],
        ["Saheliyon-ki-Bari", "Fateh Sagar", "Nature"],
        ["Bagore Ki Haveli Museum", "Gangaur Ghat", "Museum"],
        ["Sajjangarh Monsoon Palace", "Bansdara Hills", "Landmark"],
        ["Hathi Pol Bazaar", "Old City", "Shopping"],
        ["Ambrai Ghat", "Lake Pichola", "Explore"]
      ]},
      { aliases: ["kochi", "cochin"], places: [
        ["Fort Kochi waterfront", "Fort Kochi", "Explore"],
        ["Chinese fishing nets", "Fort Kochi", "Landmark"],
        ["Mattancherry Palace", "Mattancherry", "Museum"],
        ["Paradesi Synagogue", "Jew Town", "History"],
        ["Jew Town antique shops", "Mattancherry", "Shopping"],
        ["Kerala Folklore Museum", "Thevara", "Museum"],
        ["Marine Drive promenade", "Ernakulam", "Nature"],
        ["Broadway Market", "Ernakulam", "Food"]
      ]},
      { aliases: ["varanasi", "banaras"], places: [
        ["Dashashwamedh Ghat", "Old City", "Culture"],
        ["Assi Ghat", "Assi", "Explore"],
        ["Kashi Vishwanath Temple", "Vishwanath Gali", "Culture"],
        ["Sarnath", "Day trip north of Varanasi", "History"],
        ["Manikarnika Ghat", "Old City", "History"],
        ["Ramnagar Fort", "Across the Ganges", "Museum"],
        ["Banaras Hindu University", "Lanka", "Culture"],
        ["Godowlia market", "Old City", "Shopping"]
      ]},
      { aliases: ["manali"], places: [
        ["Hadimba Devi Temple", "Old Manali", "Culture"],
        ["Manu Temple", "Old Manali", "Culture"],
        ["Vashisht hot springs", "Vashisht", "Nature"],
        ["Solang Valley", "North of Manali", "Nature"],
        ["Jogini Falls trail", "Vashisht", "Outdoor"],
        ["Naggar Castle", "Naggar", "History"],
        ["Old Manali cafes", "Old Manali", "Food"],
        ["Mall Road", "Central Manali", "Shopping"]
      ]},
      { aliases: ["chennai", "madras"], places: [
        ["Kapaleeshwarar Temple", "Mylapore", "Culture"],
        ["Fort St George Museum", "George Town", "History"],
        ["Government Museum", "Egmore", "Museum"],
        ["Marina Beach", "Triplicane", "Nature"],
        ["San Thome Basilica", "Santhome", "History"],
        ["DakshinaChitra", "Muttukadu", "Culture"],
        ["Express Avenue", "Royapettah", "Shopping"],
        ["Mylapore food walk", "Mylapore", "Food"]
      ]},
      { aliases: ["hyderabad"], places: [
        ["Charminar", "Old City", "Landmark"],
        ["Golconda Fort", "Ibrahim Bagh", "History"],
        ["Salar Jung Museum", "Darulshifa", "Museum"],
        ["Chowmahalla Palace", "Old City", "History"],
        ["Mecca Masjid", "Old City", "Culture"],
        ["Hussain Sagar Lake", "Tank Bund", "Nature"],
        ["Laad Bazaar", "Charminar", "Shopping"],
        ["Shilparamam", "Madhapur", "Culture"]
      ]},
      { aliases: ["kolkata", "calcutta"], places: [
        ["Victoria Memorial", "Maidan", "Museum"],
        ["Indian Museum", "Dharmatala", "Museum"],
        ["Howrah Bridge", "Hooghly River", "Landmark"],
        ["Dakshineswar Kali Temple", "Dakshineswar", "Culture"],
        ["Marble Palace", "North Kolkata", "History"],
        ["Park Street", "Central Kolkata", "Food"],
        ["New Market", "Dharmatala", "Shopping"],
        ["Prinsep Ghat", "Hooghly River", "Nature"]
      ]},
      { aliases: ["bali"], places: [
        ["Uluwatu Temple", "Uluwatu", "Culture"],
        ["Tanah Lot Temple", "Tabanan", "Landmark"],
        ["Sacred Monkey Forest Sanctuary", "Ubud", "Nature"],
        ["Tegallalang Rice Terraces", "North of Ubud", "Nature"],
        ["Tirta Empul Temple", "Tampaksiring", "Culture"],
        ["Ubud Art Market", "Ubud", "Shopping"],
        ["Mount Batur viewpoint", "Kintamani", "Outdoor"],
        ["Sanur Beach", "Sanur", "Nature"]
      ]},
      { aliases: ["barcelona"], places: [
        ["Sagrada Familia", "Eixample", "Landmark"],
        ["Park Guell", "Gracia", "Nature"],
        ["Casa Batllo", "Passeig de Gracia", "Culture"],
        ["Gothic Quarter", "Ciutat Vella", "History"],
        ["Picasso Museum", "El Born", "Museum"],
        ["Montjuic", "Sants-Montjuic", "Nature"],
        ["La Boqueria Market", "La Rambla", "Food"],
        ["Barceloneta Beach", "La Barceloneta", "Nature"]
      ]},
      { aliases: ["amsterdam"], places: [
        ["Rijksmuseum", "Museumplein", "Museum"],
        ["Van Gogh Museum", "Museumplein", "Museum"],
        ["Anne Frank House", "Jordaan", "History"],
        ["Canal cruise", "Canal Belt", "Explore"],
        ["Vondelpark", "South Amsterdam", "Nature"],
        ["Jordaan neighbourhood", "Central Amsterdam", "Culture"],
        ["Albert Cuyp Market", "De Pijp", "Food"],
        ["Bloemenmarkt", "Singel Canal", "Shopping"]
      ]},
      { aliases: ["sydney"], places: [
        ["Sydney Opera House", "Circular Quay", "Landmark"],
        ["Sydney Harbour Bridge", "The Rocks", "Landmark"],
        ["Bondi to Coogee coastal walk", "Eastern Suburbs", "Outdoor"],
        ["Royal Botanic Garden", "Sydney Harbour", "Nature"],
        ["Taronga Zoo", "Mosman", "Nature"],
        ["The Rocks historic precinct", "Circular Quay", "History"],
        ["Manly ferry and beach", "Manly", "Explore"],
        ["Art Gallery of New South Wales", "The Domain", "Museum"]
      ]},
      { aliases: ["istanbul"], places: [
        ["Hagia Sophia", "Sultanahmet", "History"],
        ["Topkapi Palace", "Sultanahmet", "Museum"],
        ["Blue Mosque", "Sultanahmet", "Culture"],
        ["Grand Bazaar", "Beyazit", "Shopping"],
        ["Basilica Cistern", "Sultanahmet", "History"],
        ["Galata Tower", "Beyoglu", "Landmark"],
        ["Spice Bazaar", "Eminonu", "Food"],
        ["Bosphorus ferry cruise", "Eminonu", "Explore"]
      ]},
      { aliases: ["seoul"], places: [
        ["Gyeongbokgung Palace", "Jongno-gu", "History"],
        ["Bukchon Hanok Village", "Jongno-gu", "Culture"],
        ["N Seoul Tower", "Namsan", "Landmark"],
        ["Changdeokgung Palace", "Jongno-gu", "History"],
        ["Gwangjang Market", "Jongno-gu", "Food"],
        ["National Museum of Korea", "Yongsan", "Museum"],
        ["Myeongdong", "Jung-gu", "Shopping"],
        ["Hongdae arts district", "Mapo-gu", "Explore"]
      ]},
      { aliases: ["cairo"], places: [
        ["Pyramids of Giza", "Giza Plateau", "Landmark"],
        ["Great Sphinx of Giza", "Giza Plateau", "History"],
        ["Egyptian Museum", "Tahrir Square", "Museum"],
        ["Khan el-Khalili bazaar", "Islamic Cairo", "Shopping"],
        ["Citadel of Saladin", "Mokattam Hills", "History"],
        ["Al-Azhar Park", "Islamic Cairo", "Nature"],
        ["Coptic Cairo", "Old Cairo", "Culture"],
        ["Saqqara necropolis", "Day trip south of Cairo", "History"]
      ]},
      { aliases: ["cape town"], places: [
        ["Table Mountain", "Table Mountain National Park", "Outdoor"],
        ["Robben Island", "Table Bay", "History"],
        ["V&A Waterfront", "Waterfront", "Shopping"],
        ["Kirstenbosch National Botanical Garden", "Newlands", "Nature"],
        ["Bo-Kaap", "City Bowl", "Culture"],
        ["Cape Point", "Cape Peninsula", "Nature"],
        ["Boulders Beach", "Simon's Town", "Nature"],
        ["Zeitz Museum of Contemporary Art Africa", "Waterfront", "Museum"]
      ]},
      { aliases: ["san francisco"], places: [
        ["Golden Gate Bridge", "Presidio", "Landmark"],
        ["Alcatraz Island", "San Francisco Bay", "History"],
        ["Fisherman's Wharf", "Northern Waterfront", "Food"],
        ["Chinatown", "Downtown", "Culture"],
        ["Ferry Building Marketplace", "Embarcadero", "Food"],
        ["Painted Ladies", "Alamo Square", "Landmark"],
        ["Palace of Fine Arts", "Marina District", "Culture"],
        ["Lands End trail", "Outer Richmond", "Outdoor"]
      ]},
      { aliases: ["los angeles"], places: [
        ["Griffith Observatory", "Griffith Park", "Museum"],
        ["Getty Center", "Brentwood", "Museum"],
        ["Santa Monica Pier", "Santa Monica", "Explore"],
        ["Hollywood Walk of Fame", "Hollywood", "Landmark"],
        ["The Broad", "Downtown LA", "Museum"],
        ["Venice Beach boardwalk", "Venice", "Nature"],
        ["Grand Central Market", "Downtown LA", "Food"],
        ["Runyon Canyon trail", "Hollywood Hills", "Outdoor"]
      ]},
      { aliases: ["vancouver"], places: [
        ["Stanley Park Seawall", "Stanley Park", "Outdoor"],
        ["Granville Island Public Market", "False Creek", "Food"],
        ["Vancouver Art Gallery", "Downtown", "Museum"],
        ["Capilano Suspension Bridge Park", "North Vancouver", "Nature"],
        ["Grouse Mountain", "North Vancouver", "Outdoor"],
        ["Museum of Anthropology", "University of British Columbia", "Museum"],
        ["English Bay Beach", "West End", "Nature"],
        ["Gastown", "Downtown Eastside", "Culture"]
      ]},
      { aliases: ["venice"], places: [
        ["St Mark's Basilica", "Piazza San Marco", "Culture"],
        ["Doge's Palace", "Piazza San Marco", "History"],
        ["Rialto Bridge and Market", "San Polo", "Food"],
        ["Grand Canal vaporetto ride", "Grand Canal", "Explore"],
        ["Peggy Guggenheim Collection", "Dorsoduro", "Museum"],
        ["Burano island", "Venetian Lagoon", "Explore"],
        ["Gallerie dell'Accademia", "Dorsoduro", "Museum"],
        ["San Giorgio Maggiore", "Venetian Lagoon", "Culture"]
      ]},
      { aliases: ["prague"], places: [
        ["Prague Castle", "Hradcany", "History"],
        ["Charles Bridge", "Mala Strana", "Landmark"],
        ["Old Town Square", "Old Town", "Culture"],
        ["Jewish Quarter", "Josefov", "History"],
        ["Petrin Hill", "Mala Strana", "Nature"],
        ["National Museum", "New Town", "Museum"],
        ["Havelska Market", "Old Town", "Shopping"],
        ["Letna Park", "Holesovice", "Nature"]
      ]}
    ];
    const interestKinds = {
      "Culture & landmarks": ["Culture", "History", "Landmark", "Museum"],
      "Nature & outdoors": ["Nature", "Outdoor"],
      "Food & markets": ["Food", "Market"],
      History: ["History", "Culture", "Landmark"],
      Shopping: ["Shopping", "Market"],
      "Rest & wellness": ["Nature", "Outdoor"]
    };
    const themeSuggestions = (destination, interests) => {
      const normalized = ` ${destination.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, " ").trim()} `;
      const match = destinationAttractions.find((entry) => entry.aliases.some((alias) => normalized.includes(` ${alias} `)));
      if (match) {
        const places = match.places.map(([title, place, kind]) => ({ title, place, kind }));
        const wantedKinds = new Set(interests.flatMap((interest) => interestKinds[interest] || []));
        const tailored = places.filter((place) => wantedKinds.has(place.kind));
        return tailored.length ? tailored : places;
      }
      const options = interests.length ? interests : ["Local highlights"];
      const suggestions = options.map((interest) => {
        if (interest.includes("Nature")) return { title: `Visit a local park or nature area near ${destination}`, place: destination, kind: "Nature" };
        if (interest.includes("Food")) return { title: `Explore a local food market in ${destination}`, place: destination, kind: "Food" };
        if (interest.includes("History")) return { title: `Visit a historic site in ${destination}`, place: destination, kind: "History" };
        if (interest.includes("Shopping")) return { title: `Browse a local market in ${destination}`, place: destination, kind: "Shopping" };
        if (interest.includes("Rest")) return { title: `Spend a relaxed morning in ${destination}`, place: destination, kind: "Rest" };
        if (interest.includes("Culture")) return { title: `Visit a cultural landmark in ${destination}`, place: destination, kind: "Culture" };
        return { title: `Explore a local highlight in ${destination}`, place: destination, kind: "Explore" };
      });
      return suggestions;
    };
    const buildPlan = (preferences, planId) => {
      const { destination, origin, start, days, travelers, budget, transportation, currency, hotelPreference, foodPreference, ageCategories, interests, notes } = preferences;
      const suggestions = themeSuggestions(destination, interests);
      const activities = [];
      let suggestionIndex = 0;
      const add = (date, time, title, place, kind) => activities.push({ date, time, title, place, kind });
      const addSuggestion = (date, time, note) => {
        const suggestion = suggestions[suggestionIndex++];
        if (!suggestion) {
          add(date, time, `Free time for your own discoveries in ${destination}`, "Choose a nearby option that suits your pace", "Rest");
          return;
        }
        add(date, time, suggestion.title, `${suggestion.place} · ${note}`, suggestion.kind);
      };
      for (let day = 0; day < days; day += 1) {
        const date = addDaysToIso(start, day);
        if (days === 1) {
          add(date, "Flexible", "Arrival and get oriented", `${destination} · confirm arrival details`, "Transport");
          addSuggestion(date, planId === "explore" ? "09:00 AM" : "10:00 AM", "adjust for your arrival time");
          if (planId === "explore") addSuggestion(date, "02:00 PM", "leave time for lunch and local travel");
          add(date, "Flexible", "Return journey · confirm schedule", `${destination} to ${origin}`, "Transport");
        } else if (day === 0) {
          add(date, "Flexible", "Arrive, settle in, and get oriented", `${destination} · allow time for check-in`, "Transport");
          if (planId === "explore") addSuggestion(date, "03:00 PM", "optional if your arrival time allows");
        } else if (day === days - 1) {
          addSuggestion(date, "09:00 AM", "optional; confirm your departure time");
          add(date, "Flexible", "Return journey · confirm schedule", `${destination} to ${origin}`, "Transport");
        } else {
          addSuggestion(date, "09:00 AM", "check opening hours before you go");
          if (planId === "explore") {
            addSuggestion(date, "02:00 PM", "leave time for lunch and local travel");
          } else {
            add(date, "02:00 PM", "Free time for a meal, rest, or your own discoveries", `${destination} · keep this part of the day flexible`, "Rest");
          }
        }
      }
      return {
        id: planId,
        title: planId === "gentle" ? "A gentler pace" : "Explore a little more",
        summary: days === 1
          ? (planId === "gentle"
            ? "One suggested place at 10:00 AM, with arrival and return kept flexible."
            : "Two suggested places at 9:00 AM and 2:00 PM; adjust around your travel times.")
          : days === 2
            ? (planId === "gentle"
              ? "One optional place at 9:00 AM before departure; arrival day stays open."
              : "Optional stops at 3:00 PM on arrival day and 9:00 AM before departure.")
            : planId === "gentle"
              ? "One suggested place at 9:00 AM on sightseeing days, with afternoons open for rest and discoveries."
              : "Two suggested places at 9:00 AM and 2:00 PM on full days, with travel time between stops.",
        activities,
        trip: {
          origin, destination, start, end: addDaysToIso(start, days - 1), days, travelers, budget,
          currency, transportation, hotelPreference, foodPreference, ageCategories, interests,
          notes, departure: `${transportation} · details to confirm`, return: `${transportation} · details to confirm`,
          selectedPlan: planId
        }
      };
    };
    const renderPlaceLinks = (activity, destination) => {
      if (activity.time === "Flexible" || activity.kind === "Rest" || activity.kind === "Transport") return "";
      const location = String(activity.place || "").split(" · ")[0];
      const query = encodeURIComponent([activity.title, location, destination].filter(Boolean).join(" "));
      const photoUrl = `https://www.google.com/search?tbm=isch&q=${query}`;
      const mapUrl = `https://www.google.com/maps/search/?api=1&query=${query}`;
      return `<div class="activity-links"><a href="${safe(photoUrl)}" target="_blank" rel="noopener noreferrer" title="Search Google Images for ${safe(activity.title)}">View photos ↗</a><a href="${safe(mapUrl)}" target="_blank" rel="noopener noreferrer" title="Find ${safe(activity.title)} on Google Maps">Map ↗</a></div>`;
    };
    const renderPlaceLabel = (activity, className = "activity-place-label") => activity.time !== "Flexible" && activity.kind !== "Rest" && activity.kind !== "Transport"
      ? `<span class="${className}">PLACE TO VISIT</span>`
      : "";
    const renderPlanOptions = (plans) => {
      $("#plan-options").innerHTML = plans.map((plan) => {
        const days = [];
        for (let index = 0; index < plan.trip.days; index += 1) {
          if (index >= 5) break;
          const date = addDaysToIso(plan.trip.start, index);
          const items = plan.activities.filter((item) => item.date === date).map((item) => {
            const title = item.time === "Flexible" ? item.title : `${item.time} · ${item.title}`;
            const place = item.kind === "Rest" || item.kind === "Transport"
              ? ""
              : `<span>${safe(item.place)}</span>${renderPlaceLinks(item, plan.trip.destination)}`;
            const label = renderPlaceLabel(item, "plan-place-label");
            return `<div class="plan-place">${label}<span class="plan-place-title">${safe(title)}</span>${place}</div>`;
          });
          days.push(`<div class="plan-day"><strong>Day ${index + 1} · ${safe(formatDate(date))}</strong>${items.join("")}</div>`);
        }
        if (plan.trip.days > 5) days.push(`<div class="plan-day"><span>Plus ${plan.trip.days - 5} more days in your saved itinerary.</span></div>`);
        return `<article class="plan-card"><h2>${safe(plan.title)}</h2><p>${safe(plan.summary)}</p><div class="plan-meta"><strong>${safe(money(plan.trip.budget, plan.trip.currency))}</strong> target total · ${plan.trip.travelers} traveler${plan.trip.travelers === 1 ? "" : "s"}<br>${safe(plan.trip.transportation)} · ${safe(plan.trip.hotelPreference)}<br>${safe(plan.trip.foodPreference)} · ${safe(durationLabel(plan.trip.days))}</div><div class="plan-days">${days.join("")}</div><button class="button button-primary" type="button" data-choose-plan="${safe(plan.id)}">Choose this outline</button></article>`;
      }).join("");
    };
    const formatDate = (iso, options = { month: "short", day: "numeric" }) => localDate(iso).toLocaleDateString("en-US", options);
    const timeValue = (value) => {
      const match = String(value).match(/^(\d{1,2}):(\d{2})\s*(AM|PM)?$/i);
      if (!match) return 0;
      let hour = Number(match[1]);
      if (match[3]) hour = (hour % 12) + (match[3].toUpperCase() === "PM" ? 12 : 0);
      return hour * 60 + Number(match[2]);
    };
    const compareActivityTime = (first, second) => {
      const firstFlexible = first.time === "Flexible";
      const secondFlexible = second.time === "Flexible";
      const firstReturn = first.title.startsWith("Return journey");
      const secondReturn = second.title.startsWith("Return journey");
      if (firstFlexible && secondFlexible) return Number(firstReturn) - Number(secondReturn);
      if (firstFlexible) return firstReturn ? 1 : -1;
      if (secondFlexible) return secondReturn ? -1 : 1;
      return timeValue(first.time) - timeValue(second.time);
    };
    const tripDays = () => {
      const dates = [];
      const start = localDate(data.trip.start);
      const end = localDate(data.trip.end);
      for (let date = new Date(start); date <= end && dates.length < 60; date.setDate(date.getDate() + 1)) {
        dates.push([date.getFullYear(), String(date.getMonth() + 1).padStart(2, "0"), String(date.getDate()).padStart(2, "0")].join("-"));
      }
      return dates;
    };
    const tripLength = () => Number(data.trip.days) || Math.max(1, Math.round((localDate(data.trip.end) - localDate(data.trip.start)) / 86400000) + 1);
    const durationLabel = (days) => `${days} day${Number(days) === 1 ? "" : "s"}`;
    const spent = () => data.expenses.reduce((total, item) => total + Number(item.amount || 0), 0);
    const showToast = (message, duration = 2400) => {
      const toast = $("#toast");
      toast.textContent = message;
      toast.classList.add("show");
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => toast.classList.remove("show"), duration);
    };
    const updateReminderButton = () => {
      const button = $("#enable-reminders");
      if (typeof Notification === "undefined") {
        button.hidden = true;
        return;
      }
      button.hidden = false;
      if (Notification.permission === "granted") {
        button.title = "Browser reminders are enabled";
        button.setAttribute("aria-label", button.title);
      } else if (Notification.permission === "denied") {
        button.title = "Browser notifications are blocked. Change this site's notification permission in your browser settings.";
        button.setAttribute("aria-label", button.title);
      } else {
        button.title = "Enable browser reminders";
        button.setAttribute("aria-label", button.title);
      }
    };
    const activityStartTime = (activity) => {
      const match = String(activity.time).match(/^(\d{1,2}):(\d{2})\s*(AM|PM)$/i);
      if (!match) return null;
      let hour = Number(match[1]) % 12;
      if (match[3].toUpperCase() === "PM") hour += 12;
      const start = localDate(activity.date);
      start.setHours(hour, Number(match[2]), 0, 0);
      return start.getTime();
    };
    const checkUpcomingActivityReminders = () => {
      if (!currentUser) return;
      const now = Date.now();
      const upcoming = data.activities
        .map((activity) => ({ activity, startsAt: activityStartTime(activity) }))
        .filter(({ startsAt }) => startsAt !== null && startsAt >= now && startsAt - now <= reminderLeadTimeMs)
        .sort((first, second) => first.startsAt - second.startsAt);
      for (const { activity, startsAt } of upcoming) {
        const key = JSON.stringify([currentUser.email, activity.date, activity.time, activity.title, activity.place]);
        if (remindedActivities.has(key)) continue;
        remindedActivities.add(key);
        const minutesUntil = Math.ceil((startsAt - now) / 60000);
        const timing = minutesUntil > 0 ? `In about ${minutesUntil} min` : "Starting now";
        const body = `${timing} · ${activity.time} · ${activity.place}`;
        showToast(`Coming up: ${activity.title} — ${body}`, 10000);
        if (typeof Notification !== "undefined" && Notification.permission === "granted") {
          new Notification(`Upcoming: ${activity.title}`, { body });
        }
        return;
      }
    };
    const startActivityReminders = () => {
      if (reminderTimer) clearInterval(reminderTimer);
      checkUpcomingActivityReminders();
      reminderTimer = setInterval(checkUpcomingActivityReminders, 15000);
    };
    const enableBrowserReminders = async () => {
      if (typeof Notification === "undefined") {
        showToast("Browser notifications are not supported here. In-app reminders still work while this page is open.");
        return;
      }
      if (Notification.permission === "denied") {
        showToast("Browser notifications are blocked. Allow them in your browser's site settings.");
        return;
      }
      if (Notification.permission === "default") {
        const permission = await Notification.requestPermission();
        updateReminderButton();
        if (permission !== "granted") {
          showToast("Browser alerts are off. In-app reminders will still appear while this page is open.");
          return;
        }
      }
      updateReminderButton();
      showToast("Browser reminders are enabled.");
    };
    const save = async () => {
      render();
      try {
        const result = await api("/api/trip", "PUT", { trip: data });
        lastRevision = String(result.updated_at);
        return result;
      } catch (error) {
        console.error("Could not save trip:", error);
        showToast(`Could not save changes: ${error.message}`);
        return null;
      }
    };
    const renderJourney = (target) => {
      const firstDay = formatDate(data.trip.start, { weekday: "short", month: "short", day: "numeric" });
      const lastDay = formatDate(data.trip.end, { weekday: "short", month: "short", day: "numeric" });
      target.innerHTML = `
        <div class="journey-row"><div class="journey-line"><span class="journey-dot"></span></div><div class="journey-copy"><strong>Depart ${safe(data.trip.origin)} · ${safe(firstDay)}</strong><span>${safe(data.trip.departure || "Add departure details")}</span></div></div>
        <div class="journey-row"><div class="journey-line"><span class="journey-dot"></span></div><div class="journey-copy"><strong>Arrive ${safe(data.trip.destination)}</strong><span>The start of your ${tripLength()}-day adventure</span></div></div>
        <div class="journey-row"><div class="journey-line"><span class="journey-dot"></span></div><div class="journey-copy"><strong>Return home · ${safe(lastDay)}</strong><span>${safe(data.trip.return || "Add return details")} · Until next time</span></div></div>`;
    };
    const renderOverviewActivities = () => {
      const list = data.activities.slice().sort((a, b) => a.date.localeCompare(b.date) || compareActivityTime(a, b)).slice(0, 3);
      if (!list.length) {
        $("#overview-itinerary").innerHTML = '<div class="empty-state">Your itinerary is wide open. Add a little something to look forward to.</div>';
        return;
      }
      const date = list[0].date;
      $("#overview-itinerary").innerHTML = `
        <div class="day-heading"><span class="day-num">${safe(formatDate(date, { day: "numeric" }))}</span><div class="day-copy"><strong>${safe(formatDate(date, { weekday: "long", month: "long", day: "numeric" }))}</strong><span>A lovely day in ${safe(data.trip.destination.split(",")[0])}</span></div></div>
        <div class="activity-list">${list.map((item) => `<div class="activity"><span class="activity-time">${safe(item.time)}</span><span class="activity-marker"></span><div class="activity-info">${renderPlaceLabel(item)}<strong>${safe(item.title)}</strong><span>${safe(item.place)}</span>${renderPlaceLinks(item, data.trip.destination)}</div><span class="activity-kind">${safe(item.kind)}</span></div>`).join("")}</div>`;
    };
    const renderPackingPreview = () => {
      const checked = data.packing.filter((item) => item.done).length;
      const total = data.packing.length;
      $("#packing-count").textContent = `${checked} / ${total}`;
      $("#packing-progress").style.width = `${total ? checked / total * 100 : 0}%`;
      $("#packing-preview").innerHTML = data.packing.slice(0, 3).map((item) => `<div class="pack-line"><span class="check ${item.done ? "done" : ""}">${item.done ? "✓" : ""}</span><span>${safe(item.text)}</span></div>`).join("");
    };
    const renderBudgetPreview = () => {
      const total = Number(data.trip.budget) || 0;
      const current = spent();
      const remaining = Math.max(0, total - current);
      $("#budget-spent").textContent = money(current);
      $("#budget-total").textContent = `of ${money(total)}`;
      $("#budget-remaining-label").textContent = money(remaining);
      const categories = ["Stay", "Food", "Transport", "Activities", "Other"];
      const colors = categories.map((category) => Math.max(0, data.expenses.filter((item) => item.category === category).reduce((sum, item) => sum + Number(item.amount || 0), 0)));
      const max = Math.max(1, ...colors);
      $("#budget-bar").innerHTML = colors.map((amount) => `<span style="width:${amount ? Math.max(9, amount / max * 100) : 0}%;opacity:${amount ? .9 : 0}"></span>`).join("");
    };
    const renderOverview = () => {
      const trip = data.trip;
      const placeTheme = getDestinationTheme(trip.destination);
      const daysLeft = Math.ceil((localDate(trip.start) - new Date(new Date().toDateString())) / 86400000);
      const total = Number(trip.budget) || 0;
      document.body.dataset.placeTheme = placeTheme.id;
      $(".hero").dataset.wonder = placeTheme.wonder || "";
      syncWonderPanorama();
      $("#hero-theme").textContent = placeTheme.label;
      $("#hero-destination").textContent = trip.destination;
      $("#hero-meta").textContent = `${formatDate(trip.start, { month: "long", day: "numeric" })} – ${formatDate(trip.end, { month: "long", day: "numeric", year: "numeric" })}  ·  ${durationLabel(tripLength())}`;
      $("#traveler-label").textContent = `${trip.travelers} travelers`;
      $("#days-to-go").textContent = daysLeft > 0 ? `${daysLeft} days` : daysLeft === 0 ? "Today!" : "On your trip";
      $("#trip-length").textContent = durationLabel(tripLength());
      $("#budget-left").textContent = money(Math.max(0, total - spent()));
      renderOverviewActivities();
      renderJourney($("#journey-preview"));
      renderPackingPreview();
      renderBudgetPreview();
    };
    const renderItinerary = () => {
      const days = tripDays();
      if (!days.includes(selectedDay)) selectedDay = days[0] || data.trip.start;
      $("#day-tabs").innerHTML = days.map((date, index) => `<button class="day-tab ${date === selectedDay ? "active" : ""}" data-date="${safe(date)}"><strong>Day ${index + 1}</strong><span>${safe(formatDate(date, { weekday: "short", month: "short", day: "numeric" }))}</span></button>`).join("");
      $("#itinerary-day-title").textContent = formatDate(selectedDay, { weekday: "long", month: "long", day: "numeric" });
      $("#itinerary-day-subtitle").textContent = `Day ${Math.max(1, days.indexOf(selectedDay) + 1)} of ${tripLength()}`;
      const activities = data.activities.map((item, index) => ({ ...item, index })).filter((item) => item.date === selectedDay).sort(compareActivityTime);
      $("#day-activities").innerHTML = activities.length ? `<div class="activity-list">${activities.map((item) => `<div class="activity"><span class="activity-time">${safe(item.time)}</span><span class="activity-marker"></span><div class="activity-info">${renderPlaceLabel(item)}<strong>${safe(item.title)}</strong><span>${safe(item.place)}</span>${renderPlaceLinks(item, data.trip.destination)}</div><span class="activity-kind">${safe(item.kind)}</span><button class="text-link" type="button" data-remove-activity="${item.index}">Remove</button></div>`).join("")}</div>` : '<div class="empty-state">Nothing planned yet. Keep the day open or add a new activity.</div>';
      renderJourney($("#journey-detail"));
    };
    const renderPacking = () => {
      const groups = ["Essentials", "Clothing", "Tech", ...new Set(data.packing.map((item) => item.group).filter((group) => !["Essentials", "Clothing", "Tech"].includes(group)))];
      const checked = data.packing.filter((item) => item.done).length;
      $("#packing-summary").textContent = `${checked} of ${data.packing.length} packed`;
      $("#packing-groups").innerHTML = groups.map((group) => {
        const items = data.packing.map((item, index) => ({ ...item, index })).filter((item) => item.group === group);
        if (!items.length) return "";
        return `<section class="packing-group"><h3>${safe(group)} <span style="color:#98a29b;font-weight:500">· ${items.filter((item) => item.done).length}/${items.length}</span></h3>${items.map((item) => `<div class="pack-line"><button type="button" data-pack-index="${item.index}" aria-pressed="${item.done}"><span class="check ${item.done ? "done" : ""}">${item.done ? "✓" : ""}</span><span class="${item.done ? "packed" : ""}">${safe(item.text)}</span></button></div>`).join("")}</section>`;
      }).join("");
    };
    const renderBudget = () => {
      const total = Number(data.trip.budget) || 0;
      const current = spent();
      const remaining = Math.max(0, total - current);
      $("#budget-summary").innerHTML = `<div class="budget-stat"><span>Trip budget</span><strong>${money(total)}</strong></div><div class="budget-stat"><span>Spent so far</span><strong>${money(current)}</strong></div><div class="budget-stat"><span>Left to enjoy</span><strong>${money(remaining)}</strong></div>`;
      const icons = { Stay: "⌂", Food: "◉", Transport: "✈", Activities: "✦", Other: "＋" };
      $("#expense-list").innerHTML = data.expenses.length ? data.expenses.slice().reverse().map((item) => `<div class="expense-row"><span class="expense-icon">${icons[item.category] || "＋"}</span><div class="expense-copy"><strong>${safe(item.title)}</strong><span>${safe(item.category)} · Added to your trip</span></div><span class="expense-amount">${money(Number(item.amount))}</span></div>`).join("") : '<div class="empty-state">No expenses yet. Add one whenever you book or buy something.</div>';
    };
    const renderStayMeals = () => {
      $("#stays-list").innerHTML = data.stays.length ? data.stays.map((stay, index) => {
        const website = stay.website ? safe(stay.website) : "";
        return `<div class="stay-entry"><div class="entry-title-row"><strong>${safe(stay.name)}</strong><button class="text-link" type="button" data-remove-stay="${index}">Remove</button></div><span>${safe(stay.location || "Location not added")}</span><span>${safe(formatDate(stay.checkIn))} – ${safe(formatDate(stay.checkOut))}${stay.nightlyRate ? ` · ${money(Number(stay.nightlyRate))}/night` : ""}</span><span class="status-tag">${safe(stay.status)}</span>${website ? `<span><a href="${website}" target="_blank" rel="noopener noreferrer">Open booking link ↗</a></span>` : ""}${stay.notes ? `<span>${safe(stay.notes)}</span>` : ""}</div>`;
      }).join("") : '<div class="empty-state">Add a hotel, rental, or place you are considering.</div>';
      $("#meals-list").innerHTML = data.meals.length ? data.meals.map((meal, index) => ({ ...meal, index })).sort((a, b) => a.date.localeCompare(b.date) || a.time.localeCompare(b.time)).map((meal) => `<div class="meal-entry"><div class="entry-title-row"><strong>${safe(meal.meal)} · ${safe(meal.venue)}</strong><button class="text-link" type="button" data-remove-meal="${meal.index}">Remove</button></div><span>${safe(formatDate(meal.date))}${meal.time ? ` · ${safe(meal.time)}` : ""}${meal.budget ? ` · ${money(Number(meal.budget))}` : ""}</span><span class="status-tag">${safe(meal.status)}</span>${meal.notes ? `<span>${safe(meal.notes)}</span>` : ""}</div>`).join("") : '<div class="empty-state">Add a meal plan, dietary note, or restaurant reservation.</div>';
      const ageCategories = Array.isArray(data.trip.ageCategories) ? data.trip.ageCategories.join(", ") : "";
      $("#trip-notes").innerHTML = `<div class="detail-row"><span>Outbound</span><strong>${safe(data.trip.departure || "Add travel details")}</strong></div><div class="detail-row"><span>Return</span><strong>${safe(data.trip.return || "Add travel details")}</strong></div><div class="detail-row"><span>Travelers</span><strong>${Number(data.trip.travelers)}</strong></div><div class="detail-row"><span>Transportation</span><strong>${safe(data.trip.transportation || "Not set")}</strong></div><div class="detail-row"><span>Stay preference</span><strong>${safe(data.trip.hotelPreference || "Not set")}</strong></div><div class="detail-row"><span>Food preference</span><strong>${safe(data.trip.foodPreference || "Not set")}</strong></div>${ageCategories ? `<div class="detail-row"><span>Age groups</span><strong>${safe(ageCategories)}</strong></div>` : ""}<p style="margin:12px 0 0;color:var(--muted);font-size:11px;line-height:1.6">${safe(data.trip.notes || "Add preferences, accessibility details, or other trip notes.")}</p>`;
    };
    const render = () => {
      renderOverview();
      renderItinerary();
      renderPacking();
      renderBudget();
      renderStayMeals();
    };
    const showAuth = (message = "") => {
      if (reminderTimer) {
        clearInterval(reminderTimer);
        reminderTimer = null;
      }
      document.body.classList.remove("setup-mode", "landing-mode");
      document.body.classList.add("auth-mode");
      document.body.dataset.placeTheme = "world";
      $("#auth-error").textContent = message;
      $("#auth-error").hidden = !message;
    };
    const showLanding = () => {
      if (reminderTimer) {
        clearInterval(reminderTimer);
        reminderTimer = null;
      }
      document.body.classList.remove("setup-mode", "auth-mode");
      document.body.classList.add("landing-mode");
      document.body.dataset.placeTheme = "world";
      $("#auth-error").hidden = true;
    };
    const showOnboarding = () => {
      document.body.classList.remove("auth-mode", "landing-mode");
      document.body.classList.add("setup-mode");
      document.body.dataset.placeTheme = "world";
      $("#setup-details").hidden = false;
      $("#plan-choice").hidden = true;
    };
    const setPlannerIdentity = (user) => {
      currentUser = user;
      document.body.classList.remove("auth-mode", "setup-mode", "landing-mode");
      $("#profile-email").textContent = user.email;
      $("#profile-mode").textContent = "Private trip";
      $("#profile-avatar").textContent = user.email.slice(0, 1).toUpperCase();
      $("#first-name").textContent = user.email.split("@")[0];
      $("#footer-note").textContent = "Made for the joy of getting there. Your private plans are saved to your account.";
      $("#sign-out").hidden = false;
      updateReminderButton();
    };
    const loadPrivateTrip = async () => {
      const session = await api("/api/auth/me");
      if (!session.authenticated) {
        showLanding();
        return;
      }
      lastRevision = String(session.updated_at || "0");
      setPlannerIdentity(session.user);
      if (syncTimer) clearInterval(syncTimer);
      if (!session.trip) {
        showOnboarding();
        return;
      }
      data = session.trip;
      render();
      syncTimer = setInterval(syncTrip, 5000);
      startActivityReminders();
    };
    const syncTrip = async () => {
      if ($("#modal").open) return;
      try {
        const latest = await api("/api/trip");
        if (BigInt(latest.updated_at) > BigInt(lastRevision)) {
          data = latest.trip;
          lastRevision = String(latest.updated_at);
          render();
        }
      } catch (error) {
        console.warn("Trip sync failed:", error.message);
        if (error.message === "Please sign in again.") {
          if (syncTimer) clearInterval(syncTimer);
          showAuth("Your session expired. Please sign in again.");
        }
      }
    };
    const boot = async () => {
      try {
        await loadPrivateTrip();
      } catch (error) {
        showAuth(error.message);
      }
    };
    const setAuthMode = (register) => {
      registerMode = register;
      $("#auth-title").textContent = register ? "Start planning together" : "Welcome back";
      $("#auth-subtitle").textContent = register ? "Create an account to keep your private trip plans saved for your next sign-in." : "Sign in to pick up where your next adventure left off.";
      $("#auth-submit").textContent = register ? "Create account" : "Sign in";
      $("#auth-password").autocomplete = register ? "new-password" : "current-password";
      $("#auth-switch").textContent = register ? "Already have an account? Sign in" : "New here? Create an account";
      $("#auth-error").hidden = true;
    };
    const openAuth = (register) => {
      setAuthMode(register);
      document.body.classList.remove("landing-mode", "setup-mode");
      document.body.classList.add("auth-mode");
      window.scrollTo({ top: 0, behavior: "smooth" });
    };
    const setView = (name) => {
      $$(".trip-view").forEach((view) => view.classList.toggle("active", view.id === `${name}-view`));
      $$(".nav-item").forEach((item) => item.classList.toggle("active", item.dataset.view === name));
      $("#crumb-view").textContent = name.toUpperCase();
      if (name === "itinerary") renderItinerary();
      if (name === "packing") renderPacking();
      if (name === "budget") renderBudget();
      if (name === "stay") renderStayMeals();
      if (name === "overview") syncWonderPanorama();
      window.scrollTo({ top: 0, behavior: "smooth" });
    };
    const appendAssistantMessage = (text, role) => {
      const message = document.createElement("div");
      message.className = `assistant-message ${role}`;
      message.textContent = text;
      $("#assistant-messages").append(message);
      $("#assistant-messages").scrollTop = $("#assistant-messages").scrollHeight;
    };
    const answerTripQuestion = (question) => {
      const text = question.toLowerCase();
      const trip = data.trip;
      if (/budget|spent|expense|cost|money/.test(text)) {
        return `Your trip budget is ${money(Number(trip.budget))}. You've recorded ${money(spent())} in expenses, leaving ${money(Math.max(0, Number(trip.budget) - spent()))}.`;
      }
      if (/stay|hotel|accommodation|sleep|lodging/.test(text)) {
        if (!data.stays.length) return "You haven't added a place to stay yet. Open Stay & meals and choose “Add stay” to keep a hotel or rental option here.";
        return `Places you've saved:\n${data.stays.map((stay) => `${stay.name} — ${stay.location || "location not added"} (${stay.status})`).join("\n")}`;
      }
      if (/meal|food|restaurant|diet/.test(text)) {
        if (!data.meals.length) return "There are no meals saved yet. Add a restaurant, reservation, or dietary note in Stay & meals.";
        return `Your meal notes:\n${data.meals.map((meal) => `${formatDate(meal.date)} · ${meal.meal} at ${meal.venue}${meal.time ? `, ${meal.time}` : ""} (${meal.status})`).join("\n")}`;
      }
      if (/pack|luggage|bring|checklist/.test(text)) {
        const done = data.packing.filter((item) => item.done).length;
        const remaining = data.packing.filter((item) => !item.done).slice(0, 5).map((item) => item.text);
        return `You've packed ${done} of ${data.packing.length} items.${remaining.length ? ` Still on your list: ${remaining.join(", ")}${data.packing.length - done > remaining.length ? ", and more" : ""}.` : " Your list is all checked off."}`;
      }
      if (/flight|train|transport|departure|return|leave|arriv/.test(text)) {
        return `You're leaving from ${trip.origin} on ${formatDate(trip.start, { weekday: "long", month: "long", day: "numeric" })}. Outbound: ${trip.departure || "not added yet"}. Return: ${trip.return || "not added yet"} on ${formatDate(trip.end, { weekday: "long", month: "long", day: "numeric" })}.`;
      }
      if (/date|day|long|duration|when|how many/.test(text)) {
        return `Your trip to ${trip.destination} starts ${formatDate(trip.start, { weekday: "long", month: "long", day: "numeric", year: "numeric" })} and runs for ${durationLabel(tripLength())}, returning ${formatDate(trip.end, { weekday: "long", month: "long", day: "numeric", year: "numeric" })}.`;
      }
      if (/itinerary|activity|activities|plan|do there|schedule/.test(text)) {
        const activities = data.activities.slice().sort((a, b) => a.date.localeCompare(b.date) || compareActivityTime(a, b)).slice(0, 5);
        return activities.length
          ? `A few things on your itinerary:\n${activities.map((item) => `${formatDate(item.date)} · ${item.time} — ${item.title}`).join("\n")}`
          : "Your itinerary is still open. Visit Itinerary to add the places and activities you'd like to remember.";
      }
      if (/book|reserve|reservation|booking/.test(text)) {
        return "I can keep your stay and meal options organized, but I can't place bookings or confirm live availability. Add a provider's booking link and status in Stay & meals, then verify availability and terms directly with them.";
      }
      if (/note|preference|accessib|dietary|summary|summari|trip/.test(text)) {
        return `You're planning ${durationLabel(tripLength())} in ${trip.destination} for ${trip.travelers} traveler${Number(trip.travelers) === 1 ? "" : "s"}, with a budget of ${money(Number(trip.budget))}.${trip.notes ? ` Your notes: ${trip.notes}` : ""}`;
      }
      return "I can answer from your saved plan about dates, travel, budget, stays, meals, bookings, itinerary, or packing. Which part would you like to clarify?";
    };
    const askTripAssistant = (question) => {
      const trimmed = question.trim();
      if (!trimmed) return;
      appendAssistantMessage(trimmed, "user");
      appendAssistantMessage(answerTripQuestion(trimmed), "assistant");
    };
    const openModal = (title, body, onSubmit) => {
      $("#modal-title").textContent = title;
      $("#modal-body").innerHTML = body;
      const form = $("#modal-body form");
      $("#modal").showModal();
      if (form) form.addEventListener("submit", (event) => {
        event.preventDefault();
        const values = Object.fromEntries(new FormData(form).entries());
        if (onSubmit(values) !== false) $("#modal").close();
      });
    };
    const openTripEditor = () => {
      const trip = data.trip;
      openModal("Your trip details", `<form id="trip-form">
        <div class="form-grid"><div class="form-field"><label class="form-label" for="origin">Leaving from</label><input class="form-control" id="origin" name="origin" maxlength="160" required value="${safe(trip.origin)}"></div><div class="form-field"><label class="form-label" for="destination">Going to</label><input class="form-control" id="destination" name="destination" maxlength="160" required value="${safe(trip.destination)}"></div></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="start">First day of the trip</label><input class="form-control" type="date" id="start" name="start" required value="${safe(trip.start)}"></div><div class="form-field"><label class="form-label" for="days">Number of days</label><input class="form-control" type="number" min="1" max="366" id="days" name="days" required value="${tripLength()}"></div></div>
        <p class="subheading" id="return-preview" style="margin:-3px 0 13px"></p>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="travelers">Travelers</label><input class="form-control" type="number" min="1" max="30" id="travelers" name="travelers" required value="${safe(trip.travelers)}"></div><div class="form-field"><label class="form-label" for="budget">Trip budget</label><input class="form-control" type="number" min="0" max="1000000000" step="1" id="budget" name="budget" required value="${safe(trip.budget)}"></div></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="currency">Budget currency</label><select class="form-control" id="currency" name="currency"><option value="INR" ${trip.currency === "INR" ? "selected" : ""}>INR — Indian Rupee</option><option value="USD" ${!trip.currency || trip.currency === "USD" ? "selected" : ""}>USD — US Dollar</option><option value="EUR" ${trip.currency === "EUR" ? "selected" : ""}>EUR — Euro</option><option value="GBP" ${trip.currency === "GBP" ? "selected" : ""}>GBP — Pound Sterling</option></select></div><div class="form-field"><label class="form-label" for="transportation">Transportation</label><input class="form-control" id="transportation" name="transportation" maxlength="60" value="${safe(trip.transportation || "")}"></div></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="hotelPreference">Accommodation preference</label><input class="form-control" id="hotelPreference" name="hotelPreference" maxlength="100" value="${safe(trip.hotelPreference || "")}"></div><div class="form-field"><label class="form-label" for="foodPreference">Food preference</label><input class="form-control" id="foodPreference" name="foodPreference" maxlength="100" value="${safe(trip.foodPreference || "")}"></div></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="departure">Outbound details</label><input class="form-control" id="departure" name="departure" maxlength="160" value="${safe(trip.departure)}" placeholder="Flight, train, time…"></div><div class="form-field"><label class="form-label" for="return">Return details</label><input class="form-control" id="return" name="return" maxlength="160" value="${safe(trip.return)}" placeholder="Flight, train, time…"></div></div>
        <div class="form-field"><label class="form-label" for="notes">Preferences & other trip notes</label><textarea class="form-control" id="notes" name="notes" maxlength="1000" rows="3" style="height:auto;padding:10px 11px;resize:vertical">${safe(trip.notes || "")}</textarea></div>
        <div class="modal-actions"><button type="button" class="button button-outline" data-cancel>Cancel</button><button type="submit" class="button button-primary">Save trip</button></div></form>`, (values) => {
          const days = Number(values.days);
          const end = addDaysToIso(values.start, days - 1);
          const hasOutOfRangeItems = data.activities.some((item) => item.date < values.start || item.date > end)
            || data.meals.some((item) => item.date < values.start || item.date > end)
            || data.stays.some((item) => item.checkIn < values.start || item.checkOut > end);
          if (hasOutOfRangeItems) {
            showToast("Remove or reschedule existing activities, meals, or stays before shortening these dates.");
            return false;
          }
          data.trip = { ...data.trip, ...values, days, end, travelers: Number(values.travelers), budget: Number(values.budget) };
          save();
          showToast("Trip details saved");
        });
      $("[data-cancel]").addEventListener("click", () => $("#modal").close());
      const updateReturnPreview = () => {
        const start = $("#start").value;
        const days = Number($("#days").value);
        $("#return-preview").textContent = start && days > 0 ? `Expected return date: ${formatDate(addDaysToIso(start, days - 1), { weekday: "long", month: "long", day: "numeric", year: "numeric" })}` : "";
      };
      $("#start").addEventListener("change", updateReturnPreview);
      $("#days").addEventListener("input", updateReturnPreview);
      updateReturnPreview();
    };
    const openActivityEditor = () => {
      openModal("Add an activity", `<form id="activity-form">
        <div class="form-field"><label class="form-label" for="activity-title">Place or activity name</label><input class="form-control" id="activity-title" name="title" maxlength="300" placeholder="e.g., Eiffel Tower or a local café" required></div>
        <div class="form-field"><label class="form-label" for="place">Where?</label><input class="form-control" id="place" name="place" maxlength="300" placeholder="Add a location or a note"></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="activity-date">Date</label><select class="form-control" id="activity-date" name="date">${tripDays().map((date, index) => `<option value="${safe(date)}" ${date === selectedDay ? "selected" : ""}>Day ${index + 1} · ${safe(formatDate(date))}</option>`).join("")}</select></div><div class="form-field"><label class="form-label" for="time">Time</label><input class="form-control" id="time" name="time" type="time" value="10:00" required></div></div>
        <div class="form-field"><label class="form-label" for="kind">Type</label><select class="form-control" id="kind" name="kind"><option>Explore</option><option>Food</option><option>Culture</option><option>Transport</option><option>Stay</option></select></div>
        <div class="modal-actions"><button type="button" class="button button-outline" data-cancel>Cancel</button><button type="submit" class="button button-primary">Add to itinerary</button></div></form>`, (values) => {
          const [hour, minute] = values.time.split(":").map(Number);
          const time = new Date(2000, 0, 1, hour, minute).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
          data.activities.push({ ...values, time, place: values.place || data.trip.destination });
          selectedDay = values.date;
          save();
          showToast("Added to your itinerary");
        });
      $("[data-cancel]").addEventListener("click", () => $("#modal").close());
    };
    const openExpenseEditor = () => {
      openModal("Add an expense", `<form id="expense-form">
        <div class="form-field"><label class="form-label" for="expense-title">What was it for?</label><input class="form-control" id="expense-title" name="title" maxlength="300" placeholder="e.g. Dinner in Gion" required></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="amount">Amount (USD)</label><input class="form-control" id="amount" name="amount" type="number" min="0.01" max="1000000000" step="0.01" placeholder="0.00" required></div><div class="form-field"><label class="form-label" for="category">Category</label><select class="form-control" id="category" name="category"><option>Food</option><option>Stay</option><option>Transport</option><option>Activities</option><option>Other</option></select></div></div>
        <div class="modal-actions"><button type="button" class="button button-outline" data-cancel>Cancel</button><button type="submit" class="button button-primary">Save expense</button></div></form>`, (values) => {
          data.expenses.push({ title: values.title, category: values.category, amount: Number(values.amount) });
          save();
          showToast("Expense added");
        });
      $("[data-cancel]").addEventListener("click", () => $("#modal").close());
    };
    const openStayEditor = () => {
      openModal("Add a place to stay", `<form id="stay-form">
        <div class="form-field"><label class="form-label" for="stay-name">Hotel, rental, or place</label><input class="form-control" id="stay-name" name="name" maxlength="160" placeholder="Name of the accommodation" required></div>
        <div class="form-field"><label class="form-label" for="stay-location">Address or area</label><input class="form-control" id="stay-location" name="location" maxlength="200" placeholder="Neighbourhood, city, or street"></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="check-in">Check-in</label><input class="form-control" type="date" id="check-in" name="checkIn" value="${safe(data.trip.start)}" required></div><div class="form-field"><label class="form-label" for="check-out">Check-out</label><input class="form-control" type="date" id="check-out" name="checkOut" value="${safe(data.trip.end)}" required></div></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="nightly-rate">Price per night (USD)</label><input class="form-control" type="number" min="0" step="0.01" id="nightly-rate" name="nightlyRate" placeholder="Optional"></div><div class="form-field"><label class="form-label" for="stay-status">Booking status</label><select class="form-control" id="stay-status" name="status"><option>Considering</option><option>Shortlisted</option><option>Booked</option></select></div></div>
        <div class="form-field"><label class="form-label" for="stay-website">Booking or information link</label><input class="form-control" type="url" id="stay-website" name="website" maxlength="500" placeholder="https://…"></div>
        <div class="form-field"><label class="form-label" for="stay-notes">Notes</label><input class="form-control" id="stay-notes" name="notes" maxlength="300" placeholder="Confirmation reminders, amenities, etc."></div>
        <div class="modal-actions"><button type="button" class="button button-outline" data-cancel>Cancel</button><button type="submit" class="button button-primary">Save stay</button></div></form>`, (values) => {
          if (values.checkOut <= values.checkIn) {
            showToast("Check-out must be after check-in.");
            return false;
          }
          data.stays.push({ ...values, nightlyRate: Number(values.nightlyRate || 0) });
          save();
          showToast("Stay added to your trip");
        });
      $("[data-cancel]").addEventListener("click", () => $("#modal").close());
    };
    const openMealEditor = () => {
      openModal("Add a meal or reservation", `<form id="meal-form">
        <div class="form-grid"><div class="form-field"><label class="form-label" for="meal-date">Date</label><select class="form-control" id="meal-date" name="date">${tripDays().map((day, index) => `<option value="${safe(day)}">Day ${index + 1} · ${safe(formatDate(day))}</option>`).join("")}</select></div><div class="form-field"><label class="form-label" for="meal-type">Meal</label><select class="form-control" id="meal-type" name="meal"><option>Breakfast</option><option>Lunch</option><option selected>Dinner</option><option>Snack</option></select></div></div>
        <div class="form-field"><label class="form-label" for="meal-venue">Restaurant or meal note</label><input class="form-control" id="meal-venue" name="venue" maxlength="160" placeholder="Restaurant name or dietary plan" required></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="meal-time">Time</label><input class="form-control" type="time" id="meal-time" name="time"></div><div class="form-field"><label class="form-label" for="meal-budget">Estimated cost (USD)</label><input class="form-control" type="number" min="0" step="0.01" id="meal-budget" name="budget" placeholder="Optional"></div></div>
        <div class="form-grid"><div class="form-field"><label class="form-label" for="meal-status">Status</label><select class="form-control" id="meal-status" name="status"><option>Planned</option><option>Reserved</option></select></div><div class="form-field"><label class="form-label" for="meal-notes">Notes / dietary needs</label><input class="form-control" id="meal-notes" name="notes" maxlength="300" placeholder="Optional"></div></div>
        <div class="modal-actions"><button type="button" class="button button-outline" data-cancel>Cancel</button><button type="submit" class="button button-primary">Save meal</button></div></form>`, (values) => {
          const [hour, minute] = (values.time || "").split(":");
          const time = values.time ? new Date(2000, 0, 1, Number(hour), Number(minute)).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" }) : "";
          data.meals.push({ ...values, time, budget: Number(values.budget || 0) });
          save();
          showToast("Meal added to your plan");
        });
      $("[data-cancel]").addEventListener("click", () => $("#modal").close());
    };
    $("#today-label").textContent = new Date().toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" });
    const today = new Date();
    $("#setup-start").value = [today.getFullYear(), String(today.getMonth() + 1).padStart(2, "0"), String(today.getDate()).padStart(2, "0")].join("-");
    window.addEventListener("resize", syncWonderPanorama);
    $$(".nav-item").forEach((item) => item.addEventListener("click", () => setView(item.dataset.view)));
    $$("[data-go]").forEach((item) => item.addEventListener("click", () => setView(item.dataset.go)));
    $("#view-itinerary").addEventListener("click", () => setView("itinerary"));
    $("#edit-trip").addEventListener("click", openTripEditor);
    $("#edit-trip-top").addEventListener("click", openTripEditor);
    $("#edit-journey").addEventListener("click", openTripEditor);
    $("#edit-journey-2").addEventListener("click", openTripEditor);
    $("#add-activity").addEventListener("click", openActivityEditor);
    $("#add-expense").addEventListener("click", openExpenseEditor);
    $("#edit-budget").addEventListener("click", openTripEditor);
    $("#edit-trip-stay").addEventListener("click", openTripEditor);
    $("#add-stay").addEventListener("click", openStayEditor);
    $("#add-meal").addEventListener("click", openMealEditor);
    $("#assistant-form").addEventListener("submit", (event) => {
      event.preventDefault();
      const input = $("#assistant-question");
      askTripAssistant(input.value);
      input.value = "";
      input.focus();
    });
    $(".assistant-quick").addEventListener("click", (event) => {
      const button = event.target.closest("[data-prompt]");
      if (button) askTripAssistant(button.dataset.prompt);
    });
    $("#auth-switch").addEventListener("click", () => setAuthMode(!registerMode));
    $("#landing-screen").addEventListener("click", (event) => {
      const action = event.target.closest("[data-auth-action]");
      if (action) openAuth(action.dataset.authAction === "register");
    });
    $("#enable-reminders").addEventListener("click", () => {
      enableBrowserReminders().catch((error) => {
        console.error("Could not enable browser reminders:", error);
        showToast(`Could not enable browser reminders: ${error.message}`);
      });
    });
    $("#setup-form").addEventListener("submit", (event) => {
      event.preventDefault();
      const form = event.currentTarget;
      const formData = new FormData(form);
      const ageCategories = formData.getAll("ageCategories");
      const error = $("#setup-error");
      if (!ageCategories.length) {
        error.textContent = "Select at least one traveler age group.";
        error.hidden = false;
        return;
      }
      error.hidden = true;
      const preferences = {
        origin: String(formData.get("origin")).trim(),
        destination: String(formData.get("destination")).trim(),
        start: String(formData.get("start")),
        days: Number(formData.get("days")),
        budget: Number(formData.get("budget")),
        currency: String(formData.get("currency")),
        transportation: String(formData.get("transportation")),
        travelers: Number(formData.get("travelers")),
        hotelPreference: String(formData.get("hotelPreference")),
        foodPreference: String(formData.get("foodPreference")),
        ageCategories: ageCategories.map(String),
        interests: formData.getAll("interests").map(String),
        notes: String(formData.get("notes")).trim()
      };
      pendingPlans = [buildPlan(preferences, "gentle"), buildPlan(preferences, "explore")];
      renderPlanOptions(pendingPlans);
      $("#setup-details").hidden = true;
      $("#plan-choice").hidden = false;
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
    $("#back-to-setup").addEventListener("click", () => {
      $("#plan-choice").hidden = true;
      $("#setup-details").hidden = false;
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
    $("#plan-options").addEventListener("click", async (event) => {
      const button = event.target.closest("[data-choose-plan]");
      if (!button || !currentUser) return;
      const plan = pendingPlans.find((candidate) => candidate.id === button.dataset.choosePlan);
      if (!plan) return;
      $$("#plan-options [data-choose-plan]").forEach((choice) => { choice.disabled = true; });
      data = {
        ...structuredClone(seed),
        trip: structuredClone(plan.trip),
        activities: structuredClone(plan.activities),
        expenses: [],
        stays: [],
        meals: []
      };
      selectedDay = data.trip.start;
      const result = await save();
      if (!result) {
        $$("#plan-options [data-choose-plan]").forEach((choice) => { choice.disabled = false; });
        return;
      }
      setPlannerIdentity(currentUser);
      render();
      syncTimer = setInterval(syncTrip, 5000);
      startActivityReminders();
      showToast("Your private trip outline is ready.");
    });
    $("#auth-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const values = Object.fromEntries(new FormData(event.currentTarget).entries());
      $("#auth-submit").disabled = true;
      try {
        await api(registerMode ? "/api/auth/register" : "/api/auth/login", "POST", values);
        await loadPrivateTrip();
      } catch (error) {
        $("#auth-error").textContent = error.message;
        $("#auth-error").hidden = false;
      } finally {
        $("#auth-submit").disabled = false;
      }
    });
    $("#sign-out").addEventListener("click", async () => {
      try {
        await api("/api/auth/logout", "POST", {});
        if (syncTimer) clearInterval(syncTimer);
        currentUser = null;
        showLanding();
      } catch (error) {
        showToast(`Could not sign out: ${error.message}`);
      }
    });
    $("#modal-close").addEventListener("click", () => $("#modal").close());
    $("#day-tabs").addEventListener("click", (event) => {
      const button = event.target.closest("[data-date]");
      if (button) { selectedDay = button.dataset.date; renderItinerary(); }
    });
    $("#packing-groups").addEventListener("click", (event) => {
      const button = event.target.closest("[data-pack-index]");
      if (button) {
        const item = data.packing[Number(button.dataset.packIndex)];
        item.done = !item.done;
        save();
      }
    });
    $("#add-pack-form").addEventListener("submit", (event) => {
      event.preventDefault();
      const input = $("#new-pack-item");
      const text = input.value.trim();
      if (!text) return;
      data.packing.push({ text, group: "Essentials", done: false });
      input.value = "";
      save();
      showToast("Added to your packing list");
    });
    $("#day-activities").addEventListener("click", (event) => {
      const button = event.target.closest("[data-remove-activity]");
      if (button) {
        data.activities.splice(Number(button.dataset.removeActivity), 1);
        save();
      }
    });
    $("#stays-list").addEventListener("click", (event) => {
      const button = event.target.closest("[data-remove-stay]");
      if (button) {
        data.stays.splice(Number(button.dataset.removeStay), 1);
        save();
      }
    });
    $("#meals-list").addEventListener("click", (event) => {
      const button = event.target.closest("[data-remove-meal]");
      if (button) {
        data.meals.splice(Number(button.dataset.removeMeal), 1);
        save();
      }
    });
    setAuthMode(false);
    boot();
  </script>
</body>
</html>
"""


SESSION_COOKIE = "wayfarer_session"
SESSION_SECONDS = 30 * 24 * 60 * 60
PASSWORD_ROUNDS = 310_000
MAX_REQUEST_BYTES = 1_000_000
AUTH_ATTEMPTS = {}
AUTH_ATTEMPTS_LOCK = threading.Lock()


class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def database_path():
    return os.path.abspath(
        os.environ.get(
            "WAYFARER_DB_PATH",
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "wayfarer.sqlite3"),
        )
    )


def connect_database():
    connection = sqlite3.connect(database_path(), timeout=20)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    path = database_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with closing(connect_database()) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                email TEXT PRIMARY KEY,
                password_salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_email TEXT NOT NULL REFERENCES users(email) ON DELETE CASCADE,
                expires_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS trips (
                owner_email TEXT PRIMARY KEY REFERENCES users(email) ON DELETE CASCADE,
                data_json TEXT NOT NULL,
                share_token TEXT UNIQUE,
                updated_at INTEGER NOT NULL
            );
            """
        )
        with connection:
            connection.execute("UPDATE trips SET share_token = NULL")


def validate_trip(trip):
    if not isinstance(trip, dict):
        raise ApiError(400, "Trip data must be an object.")
    details = trip.get("trip")
    if not isinstance(details, dict):
        raise ApiError(400, "Trip details are missing.")
    for field in ("origin", "destination", "departure", "return", "notes"):
        value = details.get(field)
        limit = 1000 if field == "notes" else 160
        if not isinstance(value, str) or len(value) > limit:
            raise ApiError(400, "Trip details contain invalid text.")
    for field, limit in (("transportation", 60), ("hotelPreference", 100), ("foodPreference", 100)):
        value = details.get(field, "")
        if not isinstance(value, str) or len(value) > limit:
            raise ApiError(400, "Trip preferences contain invalid text.")
    if details.get("currency", "USD") not in ("INR", "USD", "EUR", "GBP"):
        raise ApiError(400, "Choose a supported budget currency.")
    for field, item_limit in (("ageCategories", 4), ("interests", 10)):
        values = details.get(field, [])
        if (
            not isinstance(values, list)
            or len(values) > item_limit
            or any(not isinstance(value, str) or not value or len(value) > 100 for value in values)
        ):
            raise ApiError(400, "Trip preferences contain an invalid %s list." % field)
    if details.get("selectedPlan", "") not in ("", "gentle", "explore"):
        raise ApiError(400, "Choose one of the available draft plans.")
    try:
        start = date.fromisoformat(details.get("start", ""))
        end = date.fromisoformat(details.get("end", ""))
    except (TypeError, ValueError):
        raise ApiError(400, "Enter valid departure and return dates.")
    days = details.get("days")
    if isinstance(days, bool) or not isinstance(days, int) or not 1 <= days <= 366:
        raise ApiError(400, "Trip length must be between 1 and 366 days.")
    if end < start or (end - start).days + 1 != days:
        raise ApiError(400, "The return date must match the trip length.")
    travelers = details.get("travelers")
    budget = details.get("budget")
    if isinstance(travelers, bool) or not isinstance(travelers, int) or not 1 <= travelers <= 30:
        raise ApiError(400, "Traveler count must be between 1 and 30.")
    if (
        isinstance(budget, bool)
        or not isinstance(budget, (int, float))
        or budget < 0
        or budget > 1_000_000_000
        or not math.isfinite(budget)
    ):
        raise ApiError(400, "Budget must be a non-negative number.")

    collections = (("activities", 500), ("packing", 500), ("expenses", 1000))
    for field, limit in collections:
        items = trip.get(field)
        if not isinstance(items, list) or len(items) > limit:
            raise ApiError(400, "Trip contains an invalid or oversized %s list." % field)
        for item in items:
            if not isinstance(item, dict):
                raise ApiError(400, "Trip list items must be objects.")
            if field == "activities":
                for key in ("time", "title", "place", "kind", "date"):
                    if not isinstance(item.get(key), str) or len(item[key]) > 300:
                        raise ApiError(400, "An activity contains invalid text.")
                try:
                    activity_date = date.fromisoformat(item["date"])
                except ValueError:
                    raise ApiError(400, "An activity has an invalid date.")
                if not start <= activity_date <= end:
                    raise ApiError(400, "Activities must fall within the trip dates.")
            elif field == "packing":
                if not isinstance(item.get("text"), str) or len(item["text"]) > 300:
                    raise ApiError(400, "A packing item contains invalid text.")
                if not isinstance(item.get("group"), str) or len(item["group"]) > 80:
                    raise ApiError(400, "A packing group contains invalid text.")
                if not isinstance(item.get("done"), bool):
                    raise ApiError(400, "Packing status must be checked or unchecked.")
            else:
                amount = item.get("amount")
                if not isinstance(item.get("title"), str) or len(item["title"]) > 300:
                    raise ApiError(400, "An expense contains invalid text.")
                if not isinstance(item.get("category"), str) or len(item["category"]) > 80:
                    raise ApiError(400, "An expense category contains invalid text.")
                if (
                    isinstance(amount, bool)
                    or not isinstance(amount, (int, float))
                    or amount < 0
                    or amount > 1_000_000_000
                    or not math.isfinite(amount)
                ):
                    raise ApiError(400, "Expense amounts must be non-negative numbers.")
    stays = trip.get("stays")
    if not isinstance(stays, list) or len(stays) > 100:
        raise ApiError(400, "Trip contains an invalid or oversized stays list.")
    for stay in stays:
        if not isinstance(stay, dict):
            raise ApiError(400, "Stay options must be objects.")
        for field, limit in (("name", 160), ("location", 200), ("status", 40), ("website", 500), ("notes", 300)):
            if not isinstance(stay.get(field), str) or len(stay[field]) > limit:
                raise ApiError(400, "A stay option contains invalid text.")
        try:
            check_in = date.fromisoformat(stay.get("checkIn", ""))
            check_out = date.fromisoformat(stay.get("checkOut", ""))
        except (TypeError, ValueError):
            raise ApiError(400, "A stay option has invalid dates.")
        if not start <= check_in < check_out <= end:
            raise ApiError(400, "Stay dates must fit within your trip.")
        website = stay["website"]
        if website:
            parsed_website = urlsplit(website)
            if parsed_website.scheme not in ("http", "https") or not parsed_website.hostname:
                raise ApiError(400, "Stay links must use http or https.")
        rate = stay.get("nightlyRate")
        if isinstance(rate, bool) or not isinstance(rate, (int, float)) or rate < 0 or rate > 1_000_000_000 or not math.isfinite(rate):
            raise ApiError(400, "Nightly rates must be non-negative numbers.")

    meals = trip.get("meals")
    if not isinstance(meals, list) or len(meals) > 500:
        raise ApiError(400, "Trip contains an invalid or oversized meals list.")
    for meal in meals:
        if not isinstance(meal, dict):
            raise ApiError(400, "Meal plans must be objects.")
        for field, limit in (("meal", 40), ("venue", 160), ("time", 40), ("status", 40), ("notes", 300)):
            if not isinstance(meal.get(field), str) or len(meal[field]) > limit:
                raise ApiError(400, "A meal plan contains invalid text.")
        try:
            meal_date = date.fromisoformat(meal.get("date", ""))
        except (TypeError, ValueError):
            raise ApiError(400, "A meal plan has an invalid date.")
        if not start <= meal_date <= end:
            raise ApiError(400, "Meals must fall within the trip dates.")
        amount = meal.get("budget")
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount < 0 or amount > 1_000_000_000 or not math.isfinite(amount):
            raise ApiError(400, "Meal budgets must be non-negative numbers.")
    try:
        encoded = json.dumps(trip, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError):
        raise ApiError(400, "Trip data could not be saved.")
    if len(encoded.encode("utf-8")) > MAX_REQUEST_BYTES:
        raise ApiError(413, "Trip data is too large.")
    return encoded


def normalize_trip(trip):
    if not isinstance(trip, dict) or not isinstance(trip.get("trip"), dict):
        return trip
    details = trip["trip"]
    if "days" not in details:
        try:
            details["days"] = (date.fromisoformat(details["end"]) - date.fromisoformat(details["start"])).days + 1
        except (KeyError, TypeError, ValueError):
            details["days"] = 1
    details.setdefault("notes", "")
    details.setdefault("currency", "USD")
    details.setdefault("transportation", "")
    details.setdefault("hotelPreference", "")
    details.setdefault("foodPreference", "")
    details.setdefault("ageCategories", [])
    details.setdefault("interests", [])
    details.setdefault("selectedPlan", "")
    trip.setdefault("stays", [])
    trip.setdefault("meals", [])
    for stay in trip.get("stays", []):
        stay.setdefault("website", "")
        stay.setdefault("notes", "")
        stay.setdefault("nightlyRate", 0)
    for meal in trip.get("meals", []):
        meal.setdefault("time", "")
        meal.setdefault("notes", "")
        meal.setdefault("budget", 0)
    return trip


class TripPlannerHandler(BaseHTTPRequestHandler):
    def _security_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        if self.headers.get("X-Forwarded-Proto", "").split(",")[0].strip().lower() == "https":
            self.send_header("Strict-Transport-Security", "max-age=31536000")

    def _send_json(self, status, payload, headers=None):
        body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._security_headers()
        if headers:
            for name, value in headers:
                self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def _send_page(self):
        body = HTML_PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._security_headers()
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        if self.headers.get("Content-Type", "").split(";")[0].strip().lower() != "application/json":
            raise ApiError(415, "Send data as JSON.")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ApiError(400, "Invalid request length.")
        if length <= 0:
            raise ApiError(400, "Request body is empty.")
        if length > MAX_REQUEST_BYTES:
            raise ApiError(413, "Request body is too large.")
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ApiError(400, "Request body must be valid JSON.")
        if not isinstance(payload, dict):
            raise ApiError(400, "Request body must be a JSON object.")
        return payload

    def _check_origin(self):
        origin = self.headers.get("Origin")
        if not origin:
            return
        scheme = self.headers.get("X-Forwarded-Proto", "http").split(",")[0].strip().lower()
        expected = "%s://%s" % (scheme, self.headers.get("Host", ""))
        if origin.rstrip("/") != expected:
            raise ApiError(403, "This request did not come from this website.")

    def _session_token(self):
        for cookie in self.headers.get("Cookie", "").split(";"):
            name, separator, value = cookie.strip().partition("=")
            if separator and name == SESSION_COOKIE:
                return value
        return ""

    def _current_user(self):
        token = self._session_token()
        if not token:
            return None
        token_hash = hashlib.sha256(token.encode("ascii", "ignore")).hexdigest()
        with closing(connect_database()) as connection:
            row = connection.execute(
                "SELECT user_email FROM sessions WHERE token_hash = ? AND expires_at > ?",
                (token_hash, int(time.time())),
            ).fetchone()
            return row["user_email"] if row else None

    def _require_user(self):
        email = self._current_user()
        if not email:
            raise ApiError(401, "Please sign in again.")
        return email

    def _session_headers(self, user_email):
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode("ascii")).hexdigest()
        now = int(time.time())
        with closing(connect_database()) as connection:
            with connection:
                connection.execute("DELETE FROM sessions WHERE expires_at <= ?", (now,))
                connection.execute(
                    "INSERT INTO sessions (token_hash, user_email, expires_at) VALUES (?, ?, ?)",
                    (token_hash, user_email, now + SESSION_SECONDS),
                )
        secure = "; Secure" if self.headers.get("X-Forwarded-Proto", "").split(",")[0].strip().lower() == "https" else ""
        cookie = "%s=%s; Path=/; HttpOnly; SameSite=Lax; Max-Age=%d%s" % (
            SESSION_COOKIE,
            token,
            SESSION_SECONDS,
            secure,
        )
        return [("Set-Cookie", cookie)]

    def _check_auth_rate(self):
        now = time.time()
        address = self.client_address[0]
        with AUTH_ATTEMPTS_LOCK:
            attempts = [stamp for stamp in AUTH_ATTEMPTS.get(address, []) if now - stamp < 300]
            if len(attempts) >= 12:
                raise ApiError(429, "Too many sign-in attempts. Please wait a few minutes.")
            attempts.append(now)
            AUTH_ATTEMPTS[address] = attempts

    def _load_trip(self, user_email):
        with closing(connect_database()) as connection:
            row = connection.execute(
                "SELECT data_json, updated_at FROM trips WHERE owner_email = ?",
                (user_email,),
            ).fetchone()
        if not row:
            return {"trip": None, "updated_at": "0"}
        return {
            "trip": normalize_trip(json.loads(row["data_json"])),
            "updated_at": str(row["updated_at"]),
        }

    def _save_trip(self, user_email, trip):
        encoded = validate_trip(trip)
        with closing(connect_database()) as connection:
            with connection:
                previous = connection.execute(
                    "SELECT updated_at FROM trips WHERE owner_email = ?", (user_email,)
                ).fetchone()
                revision = max(time.time_ns(), (previous["updated_at"] + 1) if previous else 0)
                connection.execute(
                    """
                    INSERT INTO trips (owner_email, data_json, updated_at)
                    VALUES (?, ?, ?)
                    ON CONFLICT(owner_email) DO UPDATE SET
                        data_json = excluded.data_json,
                        updated_at = excluded.updated_at
                    """,
                    (user_email, encoded, revision),
                )
        return str(revision)

    def _api_error(self, error):
        self._send_json(error.status, {"error": str(error)})

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            self._send_page()
            return
        try:
            if path == "/api/auth/me":
                user = self._current_user()
                if not user:
                    self._send_json(200, {"authenticated": False})
                    return
                trip = self._load_trip(user)
                self._send_json(
                    200,
                    {
                        "authenticated": True,
                        "user": {"email": user},
                        "trip": trip["trip"],
                        "updated_at": trip["updated_at"],
                    },
                )
                return
            if path == "/api/trip":
                self._send_json(200, self._load_trip(self._require_user()))
                return
            self._send_json(404, {"error": "Not found."})
        except ApiError as error:
            self._api_error(error)

    def do_POST(self):
        path = urlsplit(self.path).path
        try:
            self._check_origin()
            payload = self._read_json()
            if path in ("/api/auth/register", "/api/auth/login"):
                self._check_auth_rate()
                email = payload.get("email")
                password = payload.get("password")
                if not isinstance(email, str) or not isinstance(password, str):
                    raise ApiError(400, "Enter an email address and password.")
                email = email.strip().lower()
                if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                    raise ApiError(400, "Enter a valid email address.")
                if path.endswith("/register"):
                    if not 10 <= len(password) <= 128:
                        raise ApiError(400, "Use a password between 10 and 128 characters.")
                    salt = secrets.token_bytes(16)
                    password_hash = hashlib.pbkdf2_hmac(
                        "sha256", password.encode("utf-8"), salt, PASSWORD_ROUNDS
                    )
                    with closing(connect_database()) as connection:
                        with connection:
                            try:
                                connection.execute(
                                    "INSERT INTO users (email, password_salt, password_hash, created_at) VALUES (?, ?, ?, ?)",
                                    (email, salt, password_hash, int(time.time())),
                                )
                            except sqlite3.IntegrityError:
                                raise ApiError(409, "An account with that email already exists.")
                else:
                    with closing(connect_database()) as connection:
                        row = connection.execute(
                            "SELECT password_salt, password_hash FROM users WHERE email = ?",
                            (email,),
                        ).fetchone()
                    candidate = b""
                    if row and len(password) <= 128:
                        candidate = hashlib.pbkdf2_hmac(
                            "sha256", password.encode("utf-8"), row["password_salt"], PASSWORD_ROUNDS
                        )
                    if not row or not hmac.compare_digest(candidate, row["password_hash"]):
                        raise ApiError(401, "Email or password is incorrect.")
                self._send_json(
                    200,
                    {"authenticated": True, "user": {"email": email}},
                    self._session_headers(email),
                )
                return
            if path == "/api/auth/logout":
                token = self._session_token()
                if token:
                    token_hash = hashlib.sha256(token.encode("ascii", "ignore")).hexdigest()
                    with closing(connect_database()) as connection:
                        with connection:
                            connection.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
                self._send_json(
                    200,
                    {"ok": True},
                    [("Set-Cookie", "%s=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0" % SESSION_COOKIE)],
                )
                return
            self._send_json(404, {"error": "Not found."})
        except ApiError as error:
            self._api_error(error)

    def do_PUT(self):
        path = urlsplit(self.path).path
        try:
            self._check_origin()
            payload = self._read_json()
            trip = payload.get("trip")
            if path != "/api/trip":
                self._send_json(404, {"error": "Not found."})
                return
            user = self._require_user()
            revision = self._save_trip(user, trip)
            self._send_json(200, {"ok": True, "updated_at": revision})
        except ApiError as error:
            self._api_error(error)

    def log_message(self, format_string, *args):
        print("%s - request" % self.address_string())


class WSGITripPlannerHandler(TripPlannerHandler):
    def __init__(self, environ):
        self.command = environ.get("REQUEST_METHOD", "GET").upper()
        self.path = environ.get("PATH_INFO", "/")
        query = environ.get("QUERY_STRING", "")
        if query:
            self.path += "?" + query
        self.rfile = environ["wsgi.input"]
        self.wfile = BytesIO()
        self.client_address = (environ.get("REMOTE_ADDR", ""), 0)
        self.headers = Message()
        self.response_status = HTTPStatus.OK
        self.response_headers = []
        for key, value in environ.items():
            if key.startswith("HTTP_"):
                self.headers[key[5:].replace("_", "-")] = value
        for key in ("CONTENT_TYPE", "CONTENT_LENGTH"):
            if key in environ:
                self.headers[key.replace("_", "-")] = environ[key]
        if not self.headers.get("Host"):
            self.headers["Host"] = environ.get("SERVER_NAME", "")
        if not self.headers.get("X-Forwarded-Proto"):
            self.headers["X-Forwarded-Proto"] = environ.get("wsgi.url_scheme", "http")

    def send_response(self, code, message=None, explain=None):
        self.response_status = code

    def send_header(self, keyword, value):
        self.response_headers.append((keyword, value))

    def end_headers(self):
        pass


_WSGI_DATABASE_INITIALIZED = False
_WSGI_DATABASE_LOCK = threading.Lock()


def application(environ, start_response):
    global _WSGI_DATABASE_INITIALIZED
    if not _WSGI_DATABASE_INITIALIZED:
        with _WSGI_DATABASE_LOCK:
            if not _WSGI_DATABASE_INITIALIZED:
                initialize_database()
                _WSGI_DATABASE_INITIALIZED = True

    handler = WSGITripPlannerHandler(environ)
    method = handler.command
    if method == "HEAD":
        handler.do_GET()
        body = b""
    elif method in ("GET", "POST", "PUT"):
        getattr(handler, "do_" + method)()
        body = handler.wfile.getvalue()
    else:
        handler._send_json(
            HTTPStatus.METHOD_NOT_ALLOWED,
            {"error": "Method not allowed."},
            [("Allow", "GET, HEAD, POST, PUT")],
        )
        body = handler.wfile.getvalue()

    status = HTTPStatus(handler.response_status)
    start_response(
        "%d %s" % (status.value, status.phrase),
        handler.response_headers,
    )
    return [body]


def find_chrome():
    chrome = shutil.which("chrome") or shutil.which("chrome.exe")
    if chrome:
        return chrome
    for root in (
        os.environ.get("PROGRAMFILES"),
        os.environ.get("PROGRAMFILES(X86)"),
        os.environ.get("LOCALAPPDATA"),
    ):
        if root:
            candidate = os.path.join(root, "Google", "Chrome", "Application", "chrome.exe")
            if os.path.isfile(candidate):
                return candidate
    return None


def main():
    initialize_database()
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), TripPlannerHandler)
    local_url = "http://127.0.0.1:%s" % port
    print("Wayfarer is running at %s" % local_url, flush=True)
    if os.environ.get("OPEN_BROWSER", "1") != "0":
        chrome = find_chrome()
        if chrome:
            try:
                subprocess.Popen([chrome, local_url], close_fds=True)
                print("Opened Wayfarer in Google Chrome.", flush=True)
            except OSError as error:
                print("Could not launch Chrome: %s. Open %s in Chrome." % (error, local_url), flush=True)
        else:
            print("Google Chrome was not found. Open %s in Chrome." % local_url, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Wayfarer.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()