# Curiosity Stack

The corporate website of **Curiosity Stack Ltd**, published at
[https://curiositystack.dev](https://curiositystack.dev).

This is an entirely static site: the checked-in HTML, CSS and assets are the
published files. There is no build step, package manager, runtime JavaScript,
analytics, contact form or cookie storage. Fonts come from the visitor's system.
The Incised mark and serif wordmark are original assets for this site. The
selected design uses sculpted corner forms and a circular dot; its editable
sources are in `assets/logo.svg` and `assets/avatar.svg`.

The logo uses the **Tidal** gradient (`#147c88` → `#3855b9`). The interface
keeps Cobalt blue accents (`#3155b7`, `#afc5ff` in dark appearance), with
neutral off-white and charcoal surfaces. Header marks use a lighter Tidal
gradient in dark mode. Shareable SVG/PNG logo, favicon, social preview and
profile artwork have fixed neutral off-white (`#fafafa`) backgrounds.
[Logo colour studies](assets/logo-options/colour/README.md) provide six
solid/gradient alternatives and 512 × 512 PNG exports. Earlier green
studies remain available as historical artwork.

## Preview and check

From this directory:

```sh
python3 -m http.server 8000
python3 scripts/check_site.py
```

Open `http://localhost:8000`. Check light/dark appearance, a narrow viewport,
keyboard navigation and the custom `404.html`. The home page uses relative local
asset paths so it also works under `/landing/`. The 404 is self-contained so a
nested missing URL cannot break its styling; its home links use the canonical
public URL. No JavaScript is required for any content or navigation.

`assets/social-card.svg` is the source of the 1200 × 630 PNG used for social
previews. If the artwork changes, re-export that SVG to PNG using a browser or
SVG-capable graphics application. Export is only an artwork-maintenance step;
it is not a site build dependency. Export `assets/favicon.svg` at 32 × 32
for the PNG favicon and `assets/avatar.svg` at 180 × 180 for the touch icon;
set the export size rather than cropping the 512 × 512 profile source.

## Organisation avatar

`assets/avatar.png` is the Tidal mark at 512 × 512, on `#fafafa`, with
padding for GitHub's circular crop. Its colours and background stay fixed
regardless of the viewer's system appearance. `assets/avatar.svg` is its
editable source. GitHub only provides the profile-picture upload in its
signed-in web settings, not the
public REST/GraphQL APIs. In [organisation profile settings](https://github.com/organizations/stackofcuriosity/settings/profile),
choose **Upload new picture**, select `assets/avatar.png`, and confirm the crop.
Do not substitute the full horizontal wordmark for a small profile image.

## Publication

The authoritative repository is `stackofcuriosity/landing`. GitHub Pages uses
**Deploy from a branch → main → / (root)**. An empty `.nojekyll` bypasses Jekyll.
The repository has no custom Actions deployment workflow. Pushing to `main`
automatically updates the site through GitHub's managed Pages deployment.

`CNAME` must contain only `curiositystack.dev`. The same domain must also be
configured explicitly in repository Settings → Pages. Enable **Enforce HTTPS**
once GitHub has provisioned its certificate. A `.dev` domain needs working TLS
before browsers can display the site.

### DNS

Configure the GitHub Pages custom domain **before** changing public traffic.
The apex should have these four A records (one record per address):

| Type | Name | Value |
| --- | --- | --- |
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| CNAME | `www` | `stackofcuriosity.github.io` |

Optional IPv6: add four AAAA records at `@`, with values
`2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, and
`2606:50c0:8003::153`.

At initial setup the apex pointed to GoDaddy parking/forwarding addresses
`3.33.130.190` and `15.197.148.33`; replace those website A records. The existing
`www` CNAME pointed to `curiositystack.dev`; replace its target as above.
Do not remove MX, SPF, DKIM, DMARC, Google verification or unrelated records.
No wildcard record is required. GitHub redirects the configured `www` host to
the canonical apex after DNS/TLS are ready.

Organisation-level **Pages** verification uses the TXT record
`_github-pages-challenge-stackofcuriosity.curiositystack.dev`. Its real challenge
was generated in the organisation's Pages settings and the owner confirmed
successful verification on 12 December 2026. Keep that TXT record in place.
This is separate from GitHub's general organisation “Verified domain” badge.

Check the result:

```sh
dig +short curiositystack.dev A
dig +short curiositystack.dev AAAA
dig +short www.curiositystack.dev CNAME
dig +short TXT _github-pages-challenge-stackofcuriosity.curiositystack.dev
curl -I https://curiositystack.dev/
curl -I https://www.curiositystack.dev/
```

Current authoritative guidance:

- [Branch-based publication](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Custom domain and current Pages IP addresses](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
- [Organisation-level Pages domain verification](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages)

## Company information and maintenance

The registered name, company number, registered office, incorporation date and
business activities were checked against the [Companies House record](https://find-and-update.company-information.service.gov.uk/company/16878568)
on 12 December 2026. The D-U-N-S identifier `234383212` was supplied by the owner.
The owner confirmed `hello@curiositystack.dev` is operational on the same date;
MX records alone were not treated as proof of a working mailbox.

The A11 description was checked against [its website](https://a11.to/) and
[documentation](https://docs.a11.to/). It describes the company's work on services
and tooling without asserting exclusive ownership of the open-source project.

When company details change, update visible HTML and JSON-LD together, then run
the check script. Keep canonical URLs, social metadata and the sitemap aligned.
If the contact address changes, update its visible text, `mailto` link and
JSON-LD email together only after confirming the new address works. Review the
static copyright year when maintaining the site.

## Validation

The source checks cover corporate metadata consistency, local links, sitemap,
CNAME, static-only semantics, SVG/PNG files and the custom error page. CNAME
validation accepts GitHub's generated file with or without a final newline.

Additional browser testing on 12 December 2026 used Chromium and axe-core
4.14.1: light/dark appearances at 320, 390, 768 and 1440 pixels, plus the error
page in both appearances, reported no automated WCAG 2.2 AA-oriented violations.
Keyboard skip-link navigation, 200% text sizing, project-path preview and
JavaScript-disabled content were checked. No application cookies, browser
storage writes, external asset requests or runtime console errors were observed.
Automated checks do not constitute a complete accessibility certification;
manual review and other browser/screen-reader testing remain useful.

Publishing settings changes can create commits automatically through GitHub.
Review their author privacy settings as well as the site contents. Local content
commits use a GitHub no-reply identity. No credentials belong in this repository.

The site has no client-side collection of personal data; GitHub provides the
hosting infrastructure and its own operational logging. No open-source licence
has been granted for this repository.
