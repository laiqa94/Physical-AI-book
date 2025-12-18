// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  bookSidebar: [
    {
      type: 'category',
      label: 'Humanoid Robotics Book',
      items: [
        'book/introduction',
        'book/robotics-fundamentals',
        'book/motion-planning',
        'book/control-systems',
        'book/sensors-perception',
        'book/ai-humanoid-interaction',
        'book/applications',
        'book/conclusion',
        'book/rag-integration'
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Introduction',
      items: ['intro/overview', 'intro/learning-outcomes', 'intro/prerequisites'],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Module 1: Foundation of Physical AI',
      items: [
        'modules/module-1/intro',
        'modules/module-1/concepts',
        'modules/module-1/tooling',
        'modules/module-1/labs/lab-1',
        'modules/module-1/code-examples/example-1',
        'modules/module-1/summary'
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Module 2: Embodied Intelligence',
      items: [
        'modules/module-2/intro',
        'modules/module-2/concepts',
        'modules/module-2/tooling',
        'modules/module-2/labs/lab-1',
        'modules/module-2/code-examples/example-1',
        'modules/module-2/summary'
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Module 3: Humanoid Robotics Systems',
      items: [
        'modules/module-3/intro',
        'modules/module-3/concepts',
        'modules/module-3/tooling',
        'modules/module-3/summary'
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Module 4: Advanced Applications',
      items: [
        'modules/module-4/intro',
        'modules/module-4/concepts',
        'modules/module-4/tooling',
        'modules/module-4/labs/lab-1',
        'modules/module-4/code-examples/example-1',
        'modules/module-4/summary'
      ],
      collapsed: false,
    },
    {
      type: 'category',
      label: 'Capstone Project',
      items: [
        'capstone/intro'
      ],
      collapsed: false,
    },
    {
      type: 'link',
      label: 'Appendices',
      href: '/concepts/resources',
    }
  ],
};

module.exports = sidebars;