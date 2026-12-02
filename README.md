# Avica Public Tech training pack

Avica Public Tech builds and runs software for UK councils, NHS trusts, housing providers and central government bodies: council tax and benefits, payments, housing and social care systems, and citizen self-service. It also runs revenues and benefits processing on behalf of councils from its Leeds centre. About 130 public bodies rely on Avica's cloud services every day.

Avica Public Tech is **fictional**: a practice environment for Microsoft 365 Copilot training. Every person,
client, supplier and figure is invented.

**Live site:** https://ashleyjkell.github.io/avica/ (dashboard plus a download of the full pack).

## How it's built
`spec/` holds the JSON world model, datasets and content. The builder in `tools/fictional-company` renders it into
the pack, and a GitHub Actions workflow rebuilds and publishes the site on every push.

```
pip install -r tools/fictional-company/requirements.txt
python tools/fictional-company/scripts/build_pack.py .
```

To load it into a Microsoft 365 tenant, see `M365 Provisioning/README.md` inside the pack.
