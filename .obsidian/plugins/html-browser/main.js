"use strict";
var __defProp = Object.defineProperty;
var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
var __getOwnPropNames = Object.getOwnPropertyNames;
var __hasOwnProp = Object.prototype.hasOwnProperty;
var __export = (target, all) => {
  for (var name in all)
    __defProp(target, name, { get: all[name], enumerable: true });
};
var __copyProps = (to, from, except, desc) => {
  if (from && typeof from === "object" || typeof from === "function") {
    for (let key of __getOwnPropNames(from))
      if (!__hasOwnProp.call(to, key) && key !== except)
        __defProp(to, key, { get: () => from[key], enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable });
  }
  return to;
};
var __toCommonJS = (mod) => __copyProps(__defProp({}, "__esModule", { value: true }), mod);

// src/main.ts
var main_exports = {};
__export(main_exports, {
  default: () => HtmlBrowserPlugin
});
module.exports = __toCommonJS(main_exports);
var import_obsidian = require("obsidian");

// src/server.ts
var import_node_fs = require("node:fs");
var import_node_http = require("node:http");
var import_node_path = require("node:path");
var CONTENT_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".htm": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".map": "application/json; charset=utf-8",
  ".xml": "application/xml; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".md": "text/plain; charset=utf-8",
  ".csv": "text/csv; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".gif": "image/gif",
  ".webp": "image/webp",
  ".avif": "image/avif",
  ".ico": "image/x-icon",
  ".pdf": "application/pdf",
  ".woff": "font/woff",
  ".woff2": "font/woff2",
  ".ttf": "font/ttf",
  ".otf": "font/otf",
  ".mp3": "audio/mpeg",
  ".wav": "audio/wav",
  ".ogg": "audio/ogg",
  ".mp4": "video/mp4",
  ".webm": "video/webm",
  ".wasm": "application/wasm"
};
var VaultServer = class {
  constructor(root) {
    this.root = root;
  }
  server = null;
  port = 0;
  async listen() {
    if (this.server) return this.port;
    const server = (0, import_node_http.createServer)((request, response) => void this.handle(request, response));
    await new Promise((done, fail) => {
      server.once("error", fail);
      server.listen(0, "127.0.0.1", () => {
        server.off("error", fail);
        server.on("error", (error) => console.error("[html-browser] server", error));
        done();
      });
    });
    this.server = server;
    this.port = server.address().port;
    return this.port;
  }
  urlFor(vaultPath) {
    const encoded = vaultPath.split("/").map(encodeURIComponent).join("/");
    return `http://127.0.0.1:${this.port}/${encoded}`;
  }
  close() {
    this.server?.close();
    this.server = null;
  }
  async handle(request, response) {
    if (request.method !== "GET" && request.method !== "HEAD") {
      response.writeHead(405).end();
      return;
    }
    const raw = (request.url ?? "/").split(/[?#]/)[0];
    let requested;
    try {
      requested = decodeURIComponent(raw);
    } catch {
      response.writeHead(400).end();
      return;
    }
    const filePath = (0, import_node_path.resolve)(this.root, `.${requested}`);
    if (filePath !== this.root && !filePath.startsWith(this.root + import_node_path.sep)) {
      response.writeHead(403).end();
      return;
    }
    try {
      const stat = await import_node_fs.promises.stat(filePath);
      if (!stat.isFile()) {
        response.writeHead(404).end();
        return;
      }
      response.writeHead(200, {
        "Content-Type": CONTENT_TYPES[(0, import_node_path.extname)(filePath).toLowerCase()] ?? "application/octet-stream",
        "Content-Length": stat.size,
        "Cache-Control": "no-cache"
      });
      if (request.method === "HEAD") {
        response.end();
        return;
      }
      (0, import_node_fs.createReadStream)(filePath).on("error", () => response.destroy()).pipe(response);
    } catch {
      response.writeHead(404).end();
    }
  }
};

// src/main.ts
var VIEW_TYPE = "html-browser";
var EXTENSIONS = ["html", "htm"];
var WEB_VIEWER = "webviewer";
var HtmlBrowserPlugin = class extends import_obsidian.Plugin {
  server = null;
  onload() {
    this.registerView(VIEW_TYPE, (leaf) => new HandOffView(leaf, this));
    this.registerExtensions(EXTENSIONS, VIEW_TYPE);
  }
  onunload() {
    this.server?.close();
    this.server = null;
  }
  /** Swaps the hand-off view for the built-in Web viewer on the same leaf. */
  async openInWebViewer(leaf, file) {
    const url = await this.urlFor(file);
    if (!url) return;
    if (leaf.view.getViewType() !== VIEW_TYPE) return;
    try {
      await leaf.setViewState({ type: WEB_VIEWER, state: { url, navigate: true }, active: true });
    } catch (error) {
      console.error("[html-browser] could not open the Web viewer", error);
      new import_obsidian.Notice("HTML Browser: the Web viewer is unavailable; opening the file externally.");
      const app = this.app;
      await app.openWithDefaultApp(file.path);
    }
  }
  async urlFor(file) {
    if (!await this.webViewerReady()) {
      new import_obsidian.Notice("HTML Browser: enable the 'Web viewer' core plugin to open HTML files inside Obsidian.");
      return null;
    }
    const adapter = this.app.vault.adapter;
    if (!(adapter instanceof import_obsidian.FileSystemAdapter)) {
      new import_obsidian.Notice("HTML Browser: only local vaults are supported.");
      return null;
    }
    this.server ??= new VaultServer(adapter.getBasePath());
    try {
      await this.server.listen();
    } catch (error) {
      console.error("[html-browser] could not start the local file server", error);
      new import_obsidian.Notice("HTML Browser: could not start the local file server.");
      return null;
    }
    return this.server.urlFor(file.path);
  }
  /** The Web viewer is an internal plugin; it must be enabled before its view type works. */
  async webViewerReady() {
    const internal = this.app.internalPlugins;
    const record = internal?.getPluginById(WEB_VIEWER);
    if (!record) return false;
    if (record.enabled) return true;
    try {
      await record.enable();
      return true;
    } catch (error) {
      console.error("[html-browser] could not enable the Web viewer", error);
      return false;
    }
  }
};
var HandOffView = class extends import_obsidian.FileView {
  constructor(leaf, plugin) {
    super(leaf);
    this.plugin = plugin;
  }
  getViewType() {
    return VIEW_TYPE;
  }
  getIcon() {
    return "globe";
  }
  async onLoadFile(file) {
    window.setTimeout(() => void this.plugin.openInWebViewer(this.leaf, file), 0);
  }
  async onUnloadFile() {
  }
};
