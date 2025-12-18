# Quickstart Guide: Physical AI & Humanoid Robotics Book

## Getting Started

This quickstart guide will help you set up your development environment to work with the Physical AI & Humanoid Robotics book content, including all the necessary tools and technologies covered in the course.

## Prerequisites

Before beginning, ensure you have the following:

- **Python 3.8+**: Required for code examples and development
- **Basic AI/ML Knowledge**: Understanding of fundamental concepts
- **Linux Fundamentals**: Comfortable with command line operations
- **Git**: Version control for content and code examples
- **Node.js 16+**: For Docusaurus documentation framework

## Technology Setup

### 1. ROS 2 Installation

1. **Choose your ROS 2 distribution**: We recommend ROS 2 Humble Hawksbill (LTS)
2. **Follow the official installation guide**: https://docs.ros.org/en/humble/Installation.html
3. **Verify installation**:
   ```bash
   source /opt/ros/humble/setup.bash
   ros2 --version
   ```

### 2. Gazebo Simulation Setup

1. **Install Gazebo Garden** (or compatible version with your ROS 2 distribution)
2. **Test installation**:
   ```bash
   gazebo --version
   ```

### 3. Unity Installation

1. **Download Unity Hub** from https://unity.com/
2. **Install Unity 2022.3 LTS** or later
3. **Install required packages** for robotics simulation

### 4. NVIDIA Isaac Setup

1. **Install Isaac ROS** following the official documentation
2. **Set up Isaac Sim** for advanced simulation capabilities
3. **Verify installation** with provided examples

## Development Environment

### 1. Clone the Repository

```bash
git clone <repository-url>
cd physical-ai-humanoid-robotics
```

### 2. Set Up Python Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Install Docusaurus Dependencies

```bash
cd docs
npm install
```

## Working with Content

### 1. Local Development Server

```bash
cd docs
npm start
```

This will start a local development server at http://localhost:3000 with live reloading.

### 2. Building the Documentation

```bash
cd docs
npm run build
```

### 3. Testing Code Examples

Each module has associated code examples in the `docs/code-examples/` directory. To test:

```bash
cd docs/code-examples/module-1
python example-1.py
```

## Writing Process

### 1. Creating New Content

1. **Create a new branch** for your content:
   ```bash
   git checkout -b feature/module-1-chapter-2
   ```

2. **Add your content** to the appropriate module directory:
   ```bash
   # Add content to docs/modules/module-1/chapter-2.md
   ```

3. **Update the sidebar** in `sidebars.js` if adding new content:
   ```javascript
   // Add your new page to the appropriate module
   'modules/module-1/chapter-2'
   ```

### 2. Adding Code Examples

1. **Place code in the appropriate directory**:
   ```
   docs/code-examples/module-1/
   ├── example-1.py
   ├── example-1-description.md
   ```

2. **Reference code examples in your content**:
   ```markdown
   For the complete implementation, see [Example 1](/code-examples/module-1/example-1).
   ```

### 3. Including Diagrams

1. **Place diagrams in the static directory**:
   ```
   static/img/diagrams/module-1/
   ├── architecture-flow.png
   └── system-components.svg
   ```

2. **Reference diagrams in your content**:
   ```markdown
   ![System Architecture](/img/diagrams/module-1/architecture-flow.png)
   ```

## Publishing Workflow

### 1. Content Review Process

1. **Submit a Pull Request** from your feature branch to the `draft` branch
2. **Request review** from team members
3. **Address feedback** and make necessary changes
4. **Merge to draft** after approval

### 2. Production Deployment

1. **Create PR** from `draft` to `main` branch
2. **Final review** by content lead
3. **Automatic deployment** to GitHub Pages after merge

## Claude Code Integration

### 1. Content Generation

Use Claude Code for:
- Initial content drafts
- Code example verification
- Exercise creation
- Style consistency checks

### 2. Iterative Refinement

```bash
# Use Claude Code to refine existing content
claude-code --file docs/modules/module-1/chapter-1.md --prompt "Improve technical accuracy"
```

## Troubleshooting

### Common Issues

1. **ROS 2 Commands Not Found**
   - Ensure you've sourced the ROS 2 setup file
   - Check your ROS_DISTRO environment variable

2. **Docusaurus Build Fails**
   - Clear npm cache: `npm cache clean --force`
   - Delete node_modules and reinstall: `rm -rf node_modules && npm install`

3. **Code Examples Don't Run**
   - Verify Python environment is activated
   - Check that all dependencies are installed

### Getting Help

- **Documentation**: Check the official documentation for each technology
- **Community**: Join the ROS, Gazebo, or Unity communities for specific issues
- **Repository**: Open an issue in the repository for content-specific problems

## Next Steps

1. Complete the setup process
2. Review the first module content
3. Try the hands-on labs
4. Explore the code examples
5. Begin contributing to the content