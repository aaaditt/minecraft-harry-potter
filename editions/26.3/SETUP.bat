@echo off
title Harry Potter setup
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup-files\setup.ps1"
if not defined NOPAUSE pause
