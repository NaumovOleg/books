/**
 * @deepseek-ai/dsh-tui — interactive terminal coding agent over dsh-base.
 *
 * A REPL around the same core Agent the headless one-shot driver uses: create
 * one long-lived Agent, read a line, submit it as a user message, stream the
 * assistant reply to the terminal, repeat until `/exit` or EOF (Ctrl-D).
 *
 * Plain ESM, no build step. All `@deepseek-ai/dsh-*` imports resolve at runtime
 * through dsh's profile runtime resolution (the installation supplies them).
 */

import { randomUUID } from "node:crypto";
import * as readline from "node:readline/promises";
import { brandString } from "@deepseek-ai/dsh-brand";
import { installModelSelection } from "@deepseek-ai/dsh-agent";
import { createUserMessage } from "@deepseek-ai/dsh-llm";

/** Stable Cordis plugin name. */
export const name = "tui-runner";

/** Core services required before the interactive loop can start. */
export const inject = ["agentDefaultModel", "agents", "sessions"];

const RESET = "\u001B[0m";
const DIM = "\u001B[2m";
const CYAN = "\u001B[36m";

/**
 * Stream one Agent's reply to the terminal. Text goes to stdout as it arrives,
 * reasoning is dimmed on stderr, a tool call gets a one-line marker.
 * @returns a disposer that detaches the listener.
 */
function streamReply(ctx, agent, io) {
  let atLineStart = true;
  const write = (text) => {
    io.stdout.write(text);
    atLineStart = text.endsWith("\n");
  };
  const stopStream = ctx.on(
    "agent/assistant-stream",
    ({ agent: subject, frame }) => {
      if (subject !== agent) return;
      if (frame.type === "start") return;
      if (frame.type === "end") {
        if (!atLineStart) write("\n");
        return;
      }
      const chunk = frame.chunk;
      switch (chunk.type) {
        case "text-delta":
          write(chunk.text);
          return;
        case "reasoning-delta":
          if (chunk.text !== "") io.stderr.write(`${DIM}${chunk.text}${RESET}`);
          return;
        case "block-start":
          if (chunk.blockType === "tool-call") {
            if (!atLineStart) write("\n");
            write(`${CYAN}⏺ tool${RESET}\n`);
          }
          return;
        case "block-end":
          if (chunk.block.type === "tool-call" && !atLineStart) write("\n");
          return;
        default:
          return;
      }
    },
  );
  const stopError = ctx.on("agent/error", ({ agent: subject, error }) => {
    if (subject !== agent) return;
    if (!atLineStart) write("\n");
    io.stderr.write(`dsh: ${errorLine(error)}\n`);
  });
  return () => {
    stopStream();
    stopError();
  };
}

/**
 * Format an unknown error value for one terminal line.
 */
function errorLine(error) {
  if (error && typeof error === "object") {
    const code = error.code ? `${error.code}: ` : "";
    if (typeof error.message === "string") return `${code}${error.message}`;
  }
  return String(error);
}

/**
 * Create one Agent and drive an interactive read/submit/print loop.
 */
async function run(ctx, io) {
  // Loader siblings mount concurrently; wait so tools and adapters are whole.
  await ctx.get("loader")?.await();
  const agents = ctx.get("agents");
  const defaultModel = ctx.get("agentDefaultModel");
  const sessions = ctx.get("sessions");
  if (
    agents === undefined ||
    defaultModel === undefined ||
    sessions === undefined
  )
    return;

  const selection = defaultModel.currentSelection();
  const agentOptions = { provider: selection.provider, model: selection.model };
  const setup = (agentCtx) => {
    installModelSelection(agentCtx, {
      current: selection,
      assembled: undefined,
    });
  };
  const fs = ctx.get("fs");
  const cwd =
    fs === undefined ? process.cwd() : fs.processPath(await fs.resolve("."));
  const sessionId = brandString(`session-${randomUUID()}`);
  const { agent } = await agents.create({
    sessionId,
    meta: { cwd },
    agentOptions,
    setup,
  });
  await agent.whenIdle();

  const stopReply = streamReply(ctx, agent, io);
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
  });
  let done = false;
  const finish = (code) => {
    if (done) return;
    done = true;
    stopReply();
    rl.close();
    io.exit(code);
  };
  process.once("SIGINT", () => finish(0));

  io.stdout.write(
    `${DIM}dsh tui · ${selection.provider}/${selection.model}${RESET}\n`,
  );
  io.stdout.write(`${DIM}session ${sessionId} · /exit to quit${RESET}\n`);

  try {
    for (;;) {
      let line;
      try {
        line = await rl.question(`${CYAN}›${RESET} `);
      } catch {
        break; // stdin closed (Ctrl-D)
      }
      const task = line.trim();
      if (task === "") continue;
      if (task === "/exit" || task === "/quit") break;

      agent.followup(
        createUserMessage({
          content: [{ type: "text", text: task }],
          source: { kind: "user" },
        }),
      );
      await agent.whenIdle();
      if (!done) io.stdout.write("\n");
    }
    await sessions.flush(agent.session);
    finish(0);
  } finally {
    if (!done) {
      done = true;
      stopReply();
      rl.close();
    }
  }
}

/**
 * Mount the interactive terminal driver.
 */
export function apply(ctx) {
  const exit = ctx.get("appExit");
  const io = {
    stdout: process.stdout,
    stderr: process.stderr,
    exit:
      exit ??
      ((code) => {
        process.exit(code);
      }),
  };
  void run(ctx, io).catch((error) => {
    const message = error instanceof Error ? error.message : String(error);
    io.stderr.write(`dsh: ${message}\n`);
    io.exit(1);
  });
}
