# Driving the user's browser

Use it only where no API route exists: creating a Nexus draft page, and any page setting the API lacks.
Tool: `mcp__browsermcp__browser` (the Browser MCP extension in the user's Edge; deferred, load it with
ToolSearch). It acts in the user's real, signed-in tab.

## Tested 2026-12-02 (read-only walk)
1. `tab list`, then `tab select <id>` (a tab the user already has open; `goto` needs one first).
2. The signed-in header has an **Upload** button (`find "Upload"`). It opens a dialog "Upload content" with
   **Upload mod**, Upload image, Upload video.
3. **Upload mod** opens the dialog **"Create your draft mod page"**: *Mod Name*, *Short description*
   (350 characters or less), *Game* (combobox), *Category* (combobox). **Create draft** stays disabled until
   all four are filled. The dialog says details can be edited before publishing and after.
4. Cancel closed it; nothing was created.

## How to work
- Prefer `find "<text>"` and `snapshot -i` over screenshots (a screenshot timed out at 5 s once). Refs change
  after every navigation; re-find them.
- Click by text or role (`getByRole('button', { name: 'Cancel' })`); read the result before the next step.
- A step that fails stops the batch; read the page, do not retry blindly.

## What stays with the user
- Any CAPTCHA, Cloudflare check or sign-in.
- Accepting Nexus's terms and the permission, adult-content and AI-use declarations: show each and wait.
- **Publishing.** Fill and save a draft only after the name, summary, category and text were shown and
  approved; stop before Publish and say exactly what is filled in.
- Entering a password, token or key into a page. Never.

## Not yet tested
Creating the draft; the draft's later edit pages (description, images, file upload, requirements); the
publish control. Test each on the user's go-ahead, then record the field names here.
