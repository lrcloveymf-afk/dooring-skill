# API usage

## What the OSS repo actually ships

The open-source repository has **no business backend**. `src/utils/req.ts` points at a
placeholder (`http://localhost:3000/xxx` and a commented-out production host), the preview
page calls `/xxx/xxx/你的自定义接口地址`, and the root `server.js` is a Koa static server with
two HTML render routes. Treat every endpoint below as a **contract the host application is
expected to implement**, not as something this repo provides.

Consequence for this skill: never claim a page was "saved" or "published". The most a
generation task can promise is a JSON file that the editor accepts.

## Endpoint contract (documented, prefix `/api/v0`)

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/visible/h5/get?id=<tid>` | fetch a page, returns `{ pageConfig, tpl }` |
| POST | `/visible/h5/save` | persist a page, body `{ pageConfig?, tpl, tid }` |
| DELETE | `/visible/h5/del` | delete a page |
| POST | `/visible/tpl/save` | save a template, body `{ name, cate, img?, tpl, pageConfig? }` |
| DELETE | `/visible/tpl/del` | delete a template |
| GET | `/visible/tpls/free` | list free templates |
| POST | `/vip/h5/form/post` | submit form data |
| POST | `/vip/h5/form/import` | import form data |
| DELETE | `/vip/h5/form/del` | delete form data |
| POST | `/vip/check` | license check |
| POST | `/vip/checkout` | purchase |
| GET | `/vip/all`, `/vip/add`, `/vip/edit`, `/vip/del` | license record CRUD |
| GET | `/vip/gcode`, `/vip/gcode/get` | license code |

The doc leaves the file-upload and analytics chapters empty — there is no public contract
for either, so do not invent one.

## Envelope differences (easy to get wrong)

- **Editor export**: `downLoadJson` serialises the node array only → a bare `tpl`.
- **Editor autosave**: `localStorage` keeps `pointData` and `pageConfig` under separate keys.
- **API save**: `req.post("/visible/tpl/save", { name, tpl: pointData })` — the envelope is
  assembled server-side; `pageConfig` travels separately.

So a page file can be importable yet not byte-identical to what the server stores. State
which shape you produced.

## `fetch_dooring_api.py` rules

The script exists to inspect a **user-supplied** host, not to talk to a default one.

1. Disabled unless `--base-url` is passed explicitly.
2. Refuses placeholder hosts: any host containing `xxx`, or `localhost:3000`.
3. `GET` only. `POST` is limited to the `/visible/h5/*` and `/visible/tpl/*` read-shaped
   paths, and never executed without `--confirm-write`.
4. Never `/vip/*` and never license-code endpoints.
5. Never persists cookies, tokens, or `authorization` headers; no credential file is written.
6. Prints the response status, content type, and a JSON preview truncated to 2 KB.

Exit codes: `0` ok, `1` HTTP or network error, `2` refused by a rule above.

## When a task asks for backend behaviour

Say plainly that the OSS repo has no server, then offer one of:

- the JSON file plus the exact request the host must implement;
- a mock handler in the host's own framework, if the user names one.

Never silently generate a `fetch` call against a placeholder URL — it looks like it works
and returns nothing useful.