Problem: Developers and researchers running local LLMs (like Ollama, LM Studio, or llama.cpp) often unknowingly expose sensitive data through model telemetry, unexpected network calls, excessive file system access, or verbose logging that captures prompts and responses. For example, a nurse using a local model to summarize patient notes might have those notes sent to a telemetry endpoint or written to debug logs.

Who: Privacy-conscious developers, researchers, healthcare workers, and small-business owners running local AI models on their own machines who need assurance their data stays local.

Today: Users manually inspect configs, monitor network traffic with tools like Wireshark, and read through verbose documentation to audit privacy—time-consuming, error-prone, and requires expertise most don't have.

Alternatives: 
1. Manual config review + network monitoring (Wireshark, netstat) — lacks automation, misses runtime behavior, requires deep technical knowledge.
2. Generic security scanners (Lynis, OpenSCAP) — not AI-specific, don't understand model servers, telemetry formats, or local LLM architectures.

Why this wins: Purpose-built for local AI privacy: detects model-server telemetry, unauthorized outbound connections, overbroad file permissions, and sensitive data in logs. Produces an actionable Markdown report with hardening steps. Works offline, zero external dependencies, configurable for OpenAI-compatible endpoints.

VERDICT: BUILD