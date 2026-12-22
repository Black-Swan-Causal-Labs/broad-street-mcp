# Broad Street MCP 0.1.0 • release checklist

Repository: [Black-Swan-Causal-Labs/broad-street-mcp](https://github.com/Black-Swan-Causal-Labs/broad-street-mcp). Publication to PyPI and registration are separate steps.

1. Run the local validation below and review the data credits and license.
2. Confirm the main branch tests pass for the planned release commit.
3. In [PyPI publishing](https://pypi.org/manage/account/publishing/) create a pending trusted publisher for project broad-street-mcp, owner Black-Swan-Causal-Labs, repository broad-street-mcp, workflow release.yml and environment pypi. Configure that GitHub environment with a main branch restriction. See [PyPI instructions](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/).
4. Inspect the tests on main. Run Test and release manually from main with publish selected for the approved commit. Pushes alone only test. Verify PyPI version 0.1.0 and its README mcp-name marker before registration. Tag that same commit v0.1.0 and create the GitHub release. Test a clean install using uvx broad-street-mcp@0.1.0 with an MCP client.
5. Use the [official publisher](https://modelcontextprotocol.io/registry/quickstart) from the repository root with the organization's verified DNS namespace. Authenticate using the existing organization signing key in a trusted local environment. Never commit the key or send it in chat. Do not replace existing DNS keys. See [authentication](https://modelcontextprotocol.io/registry/authentication).

       mcp-publisher login dns --domain blackswancausallabs.com --private-key "$MCP_PRIVATE_KEY"
       mcp-publisher publish

6. Verify the registry record at https://registry.modelcontextprotocol.io/v0.1/servers/com.blackswancausallabs%2Fbroad-street-mcp/versions/latest and repeat the eight-tool smoke test. Confirm the 362 and 376 counts, 86 reassignments and missing address/date crosswalk. Record the public links and release commit. Future versions must agree in server.json, pyproject.toml, README, release workflow and tool metadata.

## Local validation

Run python -m pip install . jsonschema build, then python validate_manifest.py, python -m unittest discover -s tests -v and python -m build. The workflow rebuilds from the repository.
