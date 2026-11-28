export type LimitedBody = { ok: true; body: ArrayBuffer } | { ok: false };
export async function readLimitedBody(request: Request, maxBytes: number): Promise<LimitedBody> {
  const reader = request.body?.getReader();
  if (!reader) return { ok: true, body: new ArrayBuffer(0) };
  const chunks: Uint8Array[] = [];
  let size = 0;
  try {
    while (true) {
      const part = await reader.read();
      if (part.done) break;
      size += part.value.byteLength;
      if (size > maxBytes) {
        await reader.cancel();
        return { ok: false };
      }
      chunks.push(part.value);
    }
  } catch {
    return { ok: false };
  }
  const joined = new Uint8Array(size);
  let offset = 0;
  for (const chunk of chunks) {
    joined.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return { ok: true, body: joined.buffer };
}
