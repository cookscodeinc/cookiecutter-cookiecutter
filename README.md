<!--
  Auto-generated file. Do not edit directly.
  Edit docs/jekyll/README.md instead.
  Run ```make readme``` to regenerate this file
-->
<h1 id="cookiecutter-cookiecutter">cookiecutter-cookiecutter</h1>

<p><a href="LICENSE.md"><img src="https://img.shields.io/github/license/cookscodeinc/cookiecutter-cookiecutter" alt="License" /></a></p>

<p><strong>Author:</strong> Jared W. Cook<br />
<strong>Version:</strong> 0.1.0</p>

<h2 id="overview">Overview</h2>

<p><strong>cookiecutter-cookiecutter</strong> is the cookiecutter template project to rule them all. Generates cookiecutter template projects and is able to be queried by generated projects for updates.</p>

<p><strong>Utilizes:</strong><br />
The <strong>cookiecutter-cookiecutter</strong> depends on the following repositories for its documentation and sub-features.</p>
<ul>
  <li><a href="https://github.com/cookscodeinc/github-docs-cookiecutter">Github docs</a> cookiecutter template generation.</li>
  <li><a href="https://github.com/cookscodeinc/nutri-matic">Nutri-Matic</a> cookiecutter utilities for streamlining development and utilization of Cookiecutter templates.
<!-- * [Sphinx docs](https://github.com/cookscodeinc/sphinx-cookiecutter) template generation. --></li>
</ul>

<p><strong>Maintains:</strong><br />
The <strong>cookiecutter-cookiecutter</strong> is used to maintain the build and ci/cd structure for the following projects.</p>
<ul>
  <li><a href="https://github.com/cookscodeinc/github-docs-cookiecutter">github-docs-cookiecutter</a> Github docs cookiecutter template generation.</li>
  <li><a href="https://github.com/cookscodeinc/sphinx-cookiecutter">sphinx-cookiecutter</a> sphinx cookiecutter template generation.</li>
  <li><a href="https://github.com/cookscodeinc/ansible-galaxy-cookiecutter">ansible-galaxy-cookiecutter</a> Ansible Galaxy cookiecutter template + integration with Github docs cookiecutter template generation.</li>
  <li><a href="https://github.com/cookscodeinc/python3-cookiecutter">python3-cookiecutter</a> Python3 cookiecutter template project + Github docs cookiecutter template generation + Sphinx docs cookiecutter template generation.
<!-- * [typescript-cookiecutter](https://github.com/cookscodeinc/typescript-cookiecutter) Typescript cookiecutter template project + Github docs cookiecutter template generation.  --></li>
</ul>

<hr />

<p><strong>CI/CD Check List:</strong></p>

<ul>
  <li><img src="https://github.com/cookscodeinc/cookiecutter-cookiecutter/actions/workflows/dependency-check.yml/badge.svg" alt="dependency-check" /></li>
  <li><img src="https://github.com/cookscodeinc/cookiecutter-cookiecutter/actions/workflows/format-check.yml/badge.svg" alt="format-check" /></li>
  <li><img src="https://github.com/cookscodeinc/cookiecutter-cookiecutter/actions/workflows/lint-check.yml/badge.svg" alt="lint-check" /></li>
  <li><img src="https://github.com/cookscodeinc/cookiecutter-cookiecutter/actions/workflows/security-audit.yml/badge.svg" alt="security-audit" /></li>
  <li><img src="https://github.com/cookscodeinc/cookiecutter-cookiecutter/actions/workflows/spellcheck.yml/badge.svg" alt="spellcheck" /></li>
  <li><img src="https://github.com/cookscodeinc/cookiecutter-cookiecutter/actions/workflows/tests.yml/badge.svg" alt="tests" /></li>
  <li><img src="https://github.com/cookscodeinc/cookiecutter-cookiecutter/actions/workflows/typecheck.yml/badge.svg" alt="typecheck" /></li>
</ul>

<hr />

<h2 id="usage-examples">Usage Examples</h2>

<p><strong>Example 1:</strong> Pull from main branch.<br />
<strong>Note:</strong> <a href="https://github.com/cookscodeinc/nutri-matic">Nutri-Matic</a> is needed in active python environment.</p>

<div class="language-shell highlighter-rouge"><div class="highlight"><pre class="highlight"><code><span class="nv">$ </span>cookiecutter git@github.com:cookscodeinc/cookiecutter-cookiecutter.git <span class="se">\</span>
    <span class="nt">--no-input</span> <span class="se">\</span>
    <span class="nv">project_name</span><span class="o">=</span><span class="s2">"test-project"</span> <span class="se">\</span>
    <span class="nv">description</span><span class="o">=</span><span class="s2">"Cookiecutter test project."</span>
</code></pre></div></div>

<p><strong>Example 2:</strong> Pull from develop branch.</p>

<div class="language-shell highlighter-rouge"><div class="highlight"><pre class="highlight"><code><span class="nv">$ </span>cookiecutter git@github.com:cookscodeinc/cookiecutter-cookiecutter.git <span class="se">\</span>
    <span class="nt">--checkout</span> develop <span class="se">\</span>
     <span class="nt">--no-input</span> <span class="se">\</span>
    <span class="nv">project_name</span><span class="o">=</span><span class="s2">"test-project"</span> <span class="se">\</span>
    <span class="nv">description</span><span class="o">=</span><span class="s2">"Cookiecutter test project."</span>
</code></pre></div></div>

<p><strong>Note:</strong> replace <code class="language-plaintext highlighter-rouge">test-project</code> or any of the other variables with real context configuration variables.</p>

<hr />

<h2 id="getting-started">Getting Started</h2>

<ul>
  <li><a href="https://cookscodeinc.github.io/cookiecutter-cookiecutter/manual/setup-guide/requirements">Requirements</a></li>
  <li><a href="https://cookscodeinc.github.io/cookiecutter-cookiecutter/manual/introduction/installation-guide">Installation guide</a></li>
</ul>

<h3 id="cla-check-in-generated-projects">CLA check in generated projects</h3>

<p>A project generated with the <code class="language-plaintext highlighter-rouge">CLA</code> contribution model starts with two checks:</p>

<ul>
  <li><code class="language-plaintext highlighter-rouge">.github/workflows/cla.yml</code> runs CLA Assistant on GitHub.</li>
  <li><code class="language-plaintext highlighter-rouge">.forgejo/workflows/cla.yml</code> applies the same rule on a Forgejo server. GitHub ignores it.</li>
</ul>

<p>The Forgejo check needs a runner with the label <code class="language-plaintext highlighter-rouge">docker</code> whose image has Python 3, and no settings.
A server’s runner can set <code class="language-plaintext highlighter-rouge">COOKSCODEINC_FORGEJO_URL</code> (the server’s address as jobs reach it) and
<code class="language-plaintext highlighter-rouge">COOKSCODEINC_CLA_ACCOUNTS</code> (its accounts and its own allowlist); the file describes both.</p>

<p>Forgejo runs <code class="language-plaintext highlighter-rouge">.github/workflows</code> only while a project has no <code class="language-plaintext highlighter-rouge">.forgejo/workflows</code>. To run the other
generated checks on Forgejo, copy them to <code class="language-plaintext highlighter-rouge">.forgejo/workflows</code>, all except <code class="language-plaintext highlighter-rouge">cla.yml</code>: the copy would
replace the Forgejo check, which has the same name. They need a runner with the labels they name
(<code class="language-plaintext highlighter-rouge">ubuntu-latest</code>, <code class="language-plaintext highlighter-rouge">ubuntu-24.04</code>); leave out the Pages and release workflows, which only GitHub can run.</p>

<p>Push the first commit to both <code class="language-plaintext highlighter-rouge">main</code> and <code class="language-plaintext highlighter-rouge">develop</code>, so that pull requests into either one are checked.
Require <code class="language-plaintext highlighter-rouge">cla / cla (pull_request)</code> in the branch protection of <code class="language-plaintext highlighter-rouge">main</code> and <code class="language-plaintext highlighter-rouge">develop</code>; until then a red or
waiting check does not stop a merge.</p>

<p>To sign: read <code class="language-plaintext highlighter-rouge">cla/v2/agreement.md</code> and post its signing sentence as a comment on the pull request. Forgejo
does not record that comment by itself: a maintainer checks it, adds the account name to
<code class="language-plaintext highlighter-rouge">cla/v2/signatures.json</code> on the <code class="language-plaintext highlighter-rouge">cla-signatures</code> branch and runs this check again. The file has the form
<code class="language-plaintext highlighter-rouge">{"signedContributors": [{"name": "account"}]}</code>.</p>

<p>Account names on Forgejo and on GitHub are one list. A maintainer whose Forgejo name differs must be covered
before that maintainer’s first push: set <code class="language-plaintext highlighter-rouge">COOKSCODEINC_CLA_ACCOUNTS</code> on the runner (<code class="language-plaintext highlighter-rouge">local</code> maps a Forgejo
account to the name in the CLA files), or have the name added to <code class="language-plaintext highlighter-rouge">allowlist:</code> in <code class="language-plaintext highlighter-rouge">.github/workflows/cla.yml</code>,
which lets the GitHub account of that name through too. That list is read from the branch the pull request goes
into, so a pull request that adds its own author is refused. On a server where anybody can register, a name that
is allowed or has signed can be taken by somebody else.</p>

<p>An author whom Forgejo trusts to run workflows can change the check inside their own pull request: review
<code class="language-plaintext highlighter-rouge">.forgejo/workflows/cla.yml</code> in every pull request that touches it.</p>

<h2 id="documentation">Documentation</h2>

<p>The cookiecutter-cookiecutter documentation is available at <a href="https://cookscodeinc.github.io/cookiecutter-cookiecutter">docs</a>.</p>

<h2 id="contributing">Contributing</h2>

<p>If you’re interested in contributing to the cookiecutter-cookiecutter project:</p>
<ul>
  <li>Start by reading the <a href="https://cookscodeinc.github.io/cookiecutter-cookiecutter/manual/developer-resources/contribute">contributing guide</a>.</li>
  <li>Learn how to setup your local environment, in our <a href="https://cookscodeinc.github.io/cookiecutter-cookiecutter/manual/contribute/developer-guide">developer guide</a>.</li>
  <li>Look through our <a href="https://cookscodeinc.github.io/cookiecutter-cookiecutter/manual/contribute/style-guides/index">style guide</a>.</li>
</ul>

<hr />

<h2 id="authors-notes">Authors Notes</h2>
<ol>
  <li>This code is currently intended to work with cookiecutter (v2.6+) from PyPi repositories.</li>
</ol>

<h2 id="license">License</h2>

<p>Copyright (c) 2025-2026, Jared W. Cook</p>

<p>This project is licensed under the <strong>AGPL-3.0-or-later License</strong>.<br />
See the <a href="https://github.com/cookscodeinc/cookiecutter-cookiecutter/blob/main/LICENSE.md">LICENSE</a> file for the full license text.</p>

<p>This code is also available under a commercial licence from Cook's Code, Inc.: contact@cookscodeinc.com.</p>

<p>SPDX-License-Identifier: AGPL-3.0-or-later</p>

<!--
### Helpful Emojis:

📡🐋🛢️🚢 🦊💼 👨🏼‍💻🚧 📌 🌱🌳 ⏳🔑 🔫⌚ 🧼🧽 🔌💉

--->

<h2 id="local-development">Local development</h2>

<p>With Docker and the Compose plugin installed, run from the repository root:</p>

<div class="language-bash highlighter-rouge"><div class="highlight"><pre class="highlight"><code>make <span class="nt">-C</span> docs/jekyll run
</code></pre></div></div>

<p>Open <a href="http://localhost:4000/cookiecutter-cookiecutter/">http://localhost:4000/cookiecutter-cookiecutter/</a>.
The preview uses Ruby 3.3 in a container, mounts the site source read-only,
and reloads the browser when files change. No host Ruby is required.
The container uses your local user and group IDs to read private checkouts
without changing file permissions.
The first image build installs the gems; the pinned remote theme requires
network access. Existing Gemfile.lock dependencies are preserved. For a
new site without a lockfile, gems are resolved inside the image.</p>

<p>Press Ctrl+C to stop the server, or use <code class="language-plaintext highlighter-rouge">make -C docs/jekyll stop</code> to remove its container
and network. Stop one preview before starting another on the same ports.
For native development with Ruby 3.3, use <code class="language-plaintext highlighter-rouge">make -C docs/jekyll ruby-install</code> and
<code class="language-plaintext highlighter-rouge">make -C docs/jekyll jekyll-serve</code>.</p>
