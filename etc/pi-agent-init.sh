#!/usr/bin/env bash
# Initialize pi coding agent config: agent2api provider (aa-flash default).
set -eu

mkdir -p "$HOME/.pi/agent"

cat > "$HOME/.pi/agent/models.json" <<'EOF'
{
  "providers": {
    "agent2api": {
      "baseUrl": "https://agent2api.hq.sxl.net/v1",
      "api": "openai-completions",
      "apiKey": "AGENT2API_DUMMY_KEY",
      "models": [
        { "id": "aa-flash", "name": "aa-flash", "reasoning": true, "input": ["text", "image"], "contextWindow": 256000, "maxTokens": 128000 },
        { "id": "aa-pro",   "name": "aa-pro",   "reasoning": true, "input": ["text", "image"], "contextWindow": 256000, "maxTokens": 128000 },
        { "id": "aa-zdr",   "name": "aa-zdr",   "reasoning": true, "input": ["text", "image"], "contextWindow": 128000, "maxTokens": 64000 }
      ]
    }
  }
}
EOF

cat > "$HOME/.pi/agent/settings.json" <<'EOF'
{ "defaultProvider": "agent2api", "defaultModel": "aa-flash" }
EOF

echo "pi config written to $HOME/.pi/agent (models.json, settings.json)"
command -v pi >/dev/null 2>&1 && pi --list-models agent2api || true
