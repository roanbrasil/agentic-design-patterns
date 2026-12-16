/**
 * Cryptographic Attestation & Signed Messages Pattern.
 *
 * Uses HMAC-SHA256 (`node:crypto`) with constant-time comparison to sign and
 * verify inter-agent messages, preventing tampering and replay attacks.
 */

import { createHmac, timingSafeEqual } from "node:crypto";

export interface AgentEnvelope<TPayload> {
  senderId: string;
  recipientId: string;
  nonce: string;
  timestampMs: number;
  payload: TPayload;
}

export interface SignedEnvelope<TPayload> {
  envelope: AgentEnvelope<TPayload>;
  signature: string;
}

function canonicalize<TPayload>(envelope: AgentEnvelope<TPayload>): string {
  return JSON.stringify({
    senderId: envelope.senderId,
    recipientId: envelope.recipientId,
    nonce: envelope.nonce,
    timestampMs: envelope.timestampMs,
    payload: envelope.payload,
  });
}

export function signEnvelope<TPayload>(
  envelope: AgentEnvelope<TPayload>,
  secretKey: string
): SignedEnvelope<TPayload> {
  const signature = createHmac("sha256", secretKey)
    .update(canonicalize(envelope))
    .digest("hex");
  return { envelope, signature };
}

export function verifySignedEnvelope<TPayload>(
  signed: SignedEnvelope<TPayload>,
  secretKey: string,
  options: { maxSkewMs?: number; nowMs?: number; seenNonces?: Set<string> } = {}
): { valid: boolean; reason?: string } {
  const now = options.nowMs ?? Date.now();
  const maxSkewMs = options.maxSkewMs ?? 5 * 60 * 1000;

  if (Math.abs(now - signed.envelope.timestampMs) > maxSkewMs) {
    return { valid: false, reason: "Envelope timestamp outside allowed skew" };
  }

  if (options.seenNonces?.has(signed.envelope.nonce)) {
    return { valid: false, reason: "Replay detected: nonce already seen" };
  }

  const expected = createHmac("sha256", secretKey)
    .update(canonicalize(signed.envelope))
    .digest("hex");

  const sigBuf = Buffer.from(signed.signature, "hex");
  const expBuf = Buffer.from(expected, "hex");
  if (sigBuf.length !== expBuf.length || !timingSafeEqual(sigBuf, expBuf)) {
    return { valid: false, reason: "Invalid HMAC-SHA256 signature" };
  }

  options.seenNonces?.add(signed.envelope.nonce);
  return { valid: true };
}
