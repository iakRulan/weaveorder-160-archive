# ────────────────────────────────────────────────────────────────────
# StepFun (阶跃星辰) TTS provider — Audio Speech REST API via curl.
#
# Env:
#   STEPFUN_API_KEY      required
#   STEPFUN_BASE_URL     default https://api.stepfun.com/step_plan/v1
#   STEPFUN_TTS_MODEL    default stepaudio-2.5-tts
#   STEPFUN_TTS_SPEED    default 1.06 (slightly brisk for narration)
# Voices (verified): zhengpaiqingnian / cixingnansheng / wenrounvsheng
# ────────────────────────────────────────────────────────────────────

tts_check() {
  command -v curl >/dev/null || { echo "✗ curl not found in PATH." >&2; return 1; }
  command -v jq >/dev/null || { echo "✗ jq is required to build the request payload safely." >&2; return 1; }
  [[ -n "${STEPFUN_API_KEY:-}" ]] || { echo "✗ STEPFUN_API_KEY is not set." >&2; return 1; }
}

tts_install_help() {
  cat <<'EOF' >&2
To use the StepFun provider:

  export STEPFUN_API_KEY=...
  # optional
  export STEPFUN_BASE_URL=https://api.stepfun.com/step_plan/v1
  export STEPFUN_TTS_MODEL=stepaudio-2.5-tts
  export STEPFUN_TTS_SPEED=1.06

  PRESENTATION_TTS=stepfun npm run synthesize-audio --voice=zhengpaiqingnian
EOF
}

tts_synthesize() {
  local text="$1"
  local out="$2"
  local voice="${3:-}"
  [[ -z "$voice" ]] && voice="${STEPFUN_TTS_VOICE:-zhengpaiqingnian}"

  local base="${STEPFUN_BASE_URL:-https://api.stepfun.com/step_plan/v1}"
  local model="${STEPFUN_TTS_MODEL:-stepaudio-2.5-tts}"
  local speed="${STEPFUN_TTS_SPEED:-1.06}"

  local payload
  payload=$(jq -n \
    --arg t "$text" \
    --arg v "$voice" \
    --arg m "$model" \
    --arg s "$speed" \
    '{model:$m, input:$t, voice:$v, response_format:"mp3", speed:($s|tonumber)}')

  curl -fsS --max-time 120 -o "$out" -X POST "$base/audio/speech" \
    -H "Authorization: Bearer $STEPFUN_API_KEY" \
    -H "Content-Type: application/json" \
    -d "$payload" 2>/dev/null
}
