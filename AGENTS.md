# Rendering with Cinetic Studio

For new motion graphics, use the repository skill `$cinetic-studio`. It links to
`skills/cinetic-studio` so the tools and instructions stay in sync.

- Run `bash scripts/setup-studio.sh` from the repository root on a fresh checkout.
  See `examples/hello-world/README.md` for system packages. Use `.venv/bin/python`
  to run Studio tools and renderers.
- For a repeat of the paper-plane greeting, use `examples/hello-world/render.py`.
  For a different brief, create a new editable scene and follow the Studio guide.
- Use a fresh path in `out/` for each render. Review the decoded MP4 with
  `skills/cinetic-studio/scripts/review.py` and provide the movie to the user.
  Keep generated audio and video out of the source branch, as required by CI.
