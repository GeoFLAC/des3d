import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

// Maintainer sync record: general baseline DynEarthSol #114 (2026-10-31);
// PT mechanics #106, build requirements #122/#125, and the macOS GoSPL
// build fix #121 are also documented. The 3D Jaumann sign fix #173 is in the
// constitutive-update erratum.
// The saturated poromechanics update covers #134 with #146 in its base. The
// poromechanics pages and bundles and the theory pages follow master
// dc17edc4, with #182, #186 and #187 merged. Eight examples still build
// 3774df0. The velocity and traction boundary-condition
// pages follow the per-component input of #146, and the material-anisotropy
// page documents #186, both at master dc17edc4.
// The conservative remap options (#175, #176, #179, #188) on the remeshing
// page and the adiabatic thermal boundary on the temperature page follow
// master 5db05588. #193 is not documented yet.
// The reference pressure below the surface and with water loading
// (#210) is on the initial-stress, boundary-condition and remeshing pages.
// Output and VTU conversion (#145, #152), the Docker run (#119) and the EVP
// candidate rule (#161, #213, #217) follow master 98bb7a99.
// Output frames (#165, #202, #204), damping (#137), the hydraulic dt multiplier
// (#197), the creep law (#174, #213), temperature option 91 (#167) and
// NVHPC_HOST_TARGET (#203) follow master ad517c92.
// Slant-boundary corners and tractions (#221) on the boundary-condition page
// follow master de4bee29. The Duvaut-Lions rheologies (#196) on the
// rheology page and the simple-shear benchmark follow master de4bee29.
// The parameter reference, shared pore-fluid inputs, consolidation tutorial,
// mixed material properties and frame revision 5.3 follow #229 at bdccf439.
// Downloads pinned to 3774df0 keep lists.
// The parameter reference, frame revision 5.4 and the GoSPL restart (#259),
// GPU damping (#243), the dynamic-step cap (#240), GoSPL markers and option
// 101 (#241), finite-density surface diffusion (#230), the field checks (#242)
// and the link to doc/time-step.md (#238) follow master ff6288e9.
// GoSPL's own thread count (#199) is in the GoSPL page's Troubleshooting.
// RSF theory and tutorials cover #91; tutorial figures come from master 68cc2a0.
// RSF slip-state update #198. The study bundle targets master dc17edc4.
// Archived solver results were generated with its ancestor 0d76340b.
// Prescribed fault slip covers #172; its results come from master dc17edc4.


// This runs in Node.js - Don't use client-side code here (browser APIs, JSX...)

// Published at https://geoflac.github.io/DynEarthSol/ by pushing the build to
// the gh-pages branch of GeoFLAC/DynEarthSol (.github/workflows/deploy.yml).
// The old address, https://geoflac.github.io/des3d/, serves redirects.
const BASE_URL = '/DynEarthSol/';

const config: Config = {
  title: 'DynEarthSol Documentation',
  tagline: 'Using DynEarthSol (DES2D and DES3D) for geodynamics, earthquake cycles and surface processes',
  favicon: 'img/favicon.png',

  // Set the production url of your site here
  url: 'https://geoflac.github.io',
  // Set the /<baseUrl>/ pathname under which your site is served
  // For GitHub pages deployment, it is often '/<projectName>/'
  baseUrl: BASE_URL,
  trailingSlash: false,

  // GitHub pages deployment config.
  // If you aren't using GitHub pages, you don't need these.
  organizationName: 'geoflac', // Usually your GitHub org/user name.
  projectName: 'DynEarthSol', // The repository whose Pages site serves it.
  deploymentBranch: 'main',

  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',
  markdown: {
    hooks: {
      onBrokenMarkdownLinks: 'throw',
    },
  },

  // Even if you don't use internationalization, you can use this field to set
  // useful metadata like html lang. For example, if your site is Chinese, you
  // may want to replace "en" with "zh-Hans".
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
          remarkPlugins: [remarkMath],
          rehypePlugins: [[rehypeKatex, {output: 'html'}]],
          lastVersion: 'current',
          versions: {
            current: {
              label: 'Latest',
              path: '',
            },
          },
          // Please change this to your repo.
          // Remove this to remove the "edit this page" links.
          // editUrl:
          //   'https://github.com/facebook/docusaurus/tree/main/packages/create-docusaurus/templates/shared/',
        },
        blog: {
          showReadingTime: true,
          feedOptions: {
            type: ['rss', 'atom'],
            xslt: true,
          },
          // Please change this to your repo.
          // Remove this to remove the "edit this page" links.
          // editUrl:
          //   'https://github.com/GeoFLAC/des3d/',
          // Useful options to enforce blogging best practices
          onInlineTags: 'warn',
          onInlineAuthors: 'warn',
          onUntruncatedBlogPosts: 'warn',
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  plugins: [
    [
      '@docusaurus/plugin-client-redirects',
      {
        // Category pages renamed in the 2026 reorganization.
        redirects: [
          {from: '/docs/category/usage', to: '/docs/category/user-guide'},
          {from: '/docs/category/tutorials', to: '/docs/category/fundamental-mechanics'},
        ],
      },
    ],
  ],

  themes: [
    [
      require.resolve('@easyops-cn/docusaurus-search-local'),
      {
        hashed: true,
        language: ['en'],
        indexDocs: true,
        indexPages: false,
        docsRouteBasePath: '/docs',
      },
    ],
  ],

  themeConfig: {
    // Replace with your project's social card
    image: 'img/docusaurus-social-card.jpg',
    navbar: {
      title: 'Main',
      logo: {
        alt: 'GeoFLAC Logo',
        src: 'img/logo.svg',
      },
      items: [
        {to: '/docs/intro', position: 'left', label: 'Overview'},
        {to: '/docs/getting-started/quickstart', position: 'left', label: 'Quickstart'},
        {to: '/docs/category/getting-started', position: 'left', label: 'Getting started'},
        {to: '/docs/category/tutorial', position: 'left', label: 'Tutorials'},
        {to: '/docs/category/user-guide', position: 'left', label: 'User guide'},
        {to: '/docs/category/theory', position: 'left', label: 'Theory'},
        {to: '/docs/benchmarks', position: 'left', label: 'Benchmarks'},
        {to: '/docs/category/reference', position: 'left', label: 'Reference'},
        {
          type: 'docsVersionDropdown',
          position: 'right',
        },
        {
          href: 'https://github.com/GeoFLAC/DynEarthSol',
          label: 'GitHub',
          position: 'right',
        },
        // {to: '/blog', label: 'Blog', position: 'left'},
        // {
        //   href: 'https://github.com/facebook/docusaurus',
        //   label: 'GitHub',
        //   position: 'right',
        // },
      ],
    },
    footer: {
      style: 'dark',
      links: [
        {
          title: 'Documentation',
          items: [
            {label: 'Overview', to: '/docs/intro'},
            {label: 'Quickstart', to: '/docs/getting-started/quickstart'},
            {label: 'Getting started', to: '/docs/category/getting-started'},
            {label: 'Tutorials', to: '/docs/category/tutorial'},
            {label: 'User guide', to: '/docs/category/user-guide'},
            {label: 'Theory', to: '/docs/category/theory'},
            {label: 'Benchmarks', to: '/docs/benchmarks'},
            {label: 'Reference', to: '/docs/category/reference'},
            {label: 'Developer guide', to: '/docs/category/developer-guide'},
          ],
        },
        {
          title: 'Community',
          items: [
            {
              label: 'GeoFLAC on GitHub',
              href: 'https://github.com/GeoFLAC/',
            },
          ],
        },
        {
          title: 'More',
          items: [
            // {
            //   label: 'Blog',
            //   to: '/blog',
            // },
            {
              label: 'DynEarthSol on GitHub',
              href: 'https://github.com/GeoFLAC/DynEarthSol/',
            },
            {
              label: 'LAGHOST on GitHub',
              href: 'https://github.com/GeoFLAC/Laghost/',
            },
          ],
        },
      ],
      copyright: `Copyright © ${new Date().getFullYear()} Team GeoFLAC. Built with Docusaurus. Supported by the National Science Foundation Award 2104002.
  <br/>
  <a href="https://www.nsf.gov/" target="_blank" rel="noopener noreferrer">
    <img src="${BASE_URL}img/nsf-logo.png" alt="NSF Logo" style="height:40px; margin-top:8px;"/>
  </a>`,
    },
    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
    },

    // stylesheets: [
    //   {
    //     href: 'https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css', // Example CDN URL for a recent KaTeX
    //     type: 'text/css',
    //   },
    // ],
  } satisfies Preset.ThemeConfig,
};

export default config;
