@echo off
REM Launch Claude Code in headless mode to play STS2
REM Output streams to stream.jsonl for the watcher to pick up
REM Run watcher.py in a separate terminal to see thinking in-game

set SCRIPT_DIR=%~dp0
set STREAM_FILE=%SCRIPT_DIR%stream.jsonl
set REPO_DIR=%SCRIPT_DIR%..

REM Set working directory to repo root so claude doesn't reset cwd
cd /d "%REPO_DIR%"

REM Clear previous stream
if exist "%STREAM_FILE%" del "%STREAM_FILE%"

REM Create empty stream file so watcher can start tailing immediately
type nul > "%STREAM_FILE%"

echo ============================================
echo   Vakuu - STS2 AI Player
echo   Stream: %STREAM_FILE%
echo   Run watcher.py in another terminal:
echo     py "%SCRIPT_DIR%watcher.py"
echo ============================================
echo.

claude ^
  --print ^
  --verbose ^
  --output-format stream-json ^
  --model sonnet ^
  --permission-mode bypassPermissions ^
  --allowedTools "Bash" ^
  --append-system-prompt-file "%SCRIPT_DIR%prompt.txt" ^
  -p "Play Slay the Spire 2. Start a new Ironclad run and try to beat Act 1. Use the CLI: py sts2.py <command>. Think carefully about each decision." ^
  > "%STREAM_FILE%"

echo.
echo Session ended.
pause
