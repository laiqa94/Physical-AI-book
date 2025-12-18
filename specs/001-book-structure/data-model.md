# Data Model: Physical AI & Humanoid Robotics Book

## Core Entities

### Book Module
- **name**: String (e.g., "Foundation of Physical AI")
- **description**: String (module overview)
- **learningObjectives**: Array<String> (specific skills/knowledge)
- **prerequisites**: Array<String> (required knowledge/skills)
- **duration**: Number (estimated hours to complete)
- **chapters**: Array<Chapter> (ordered list of chapters in module)
- **difficultyLevel**: Enum ("beginner", "intermediate", "advanced")
- **technologyStack**: Array<String> (technologies covered in module)

### Chapter
- **title**: String (chapter name)
- **wordCount**: Number (estimated length)
- **learningObjectives**: Array<String> (specific to this chapter)
- **prerequisites**: Array<String> (knowledge needed for this chapter)
- **contentSections**: Array<ContentSection> (ordered sections)
- **codeExamples**: Array<CodeExample> (examples in this chapter)
- **exercises**: Array<Exercise> (practice problems)
- **diagrams**: Array<Diagram> (visual aids)

### ContentSection
- **title**: String (section heading)
- **type**: Enum ("theory", "concept", "tooling", "application", "integration")
- **content**: String (Markdown-formatted content)
- **learningOutcome**: String (what student should understand after reading)
- **duration**: Number (estimated time to read/understand)

### CodeExample
- **title**: String (description of the example)
- **language**: String ("python", "ros2", "bash", etc.)
- **code**: String (actual code content)
- **explanation**: String (what the code does and why)
- **expectedOutput**: String (what should happen when code runs)
- **difficulty**: Enum ("basic", "intermediate", "advanced")

### Exercise
- **title**: String (exercise name)
- **type**: Enum ("concept-check", "hands-on-lab", "challenge-problem")
- **description**: String (what student needs to do)
- **difficulty**: Enum ("basic", "intermediate", "advanced")
- **estimatedTime**: Number (minutes to complete)
- **solution**: String (reference solution if applicable)
- **validationCriteria**: Array<String> (how to verify completion)

### Diagram
- **title**: String (diagram name)
- **type**: Enum ("architecture", "flow", "process", "system", "code-structure")
- **description**: String (what the diagram illustrates)
- **source**: String (path to diagram source file)
- **altText**: String (accessibility description)

### Technology
- **name**: String (e.g., "ROS 2", "Gazebo", "Unity", "NVIDIA Isaac", "VLA")
- **version**: String (recommended version)
- **purpose**: String (why this technology is needed)
- **integrationPoints**: Array<String> (where it's used in the book)
- **prerequisites**: Array<String> (what's needed to use this technology)

## Relationships

### Module Contains Chapters
- BookModule has 1..20 Chapters
- Chapter belongs to exactly 1 BookModule

### Chapter Contains Content
- Chapter has 1..10 ContentSections
- Chapter has 0..10 CodeExamples
- Chapter has 0..5 Exercises
- Chapter has 0..5 Diagrams

### Technology Used By
- Technology is used by 0..100 ContentSections
- Technology is referenced in 0..50 CodeExamples

## Validation Rules

### Module Validation
- Each module must have at least 3 chapters
- Module difficulty level must be consistent with contained chapters
- Learning objectives must be measurable and specific
- Prerequisites must be covered in earlier modules or be basic requirements

### Chapter Validation
- Chapter word count must be between 2000 and 3500 words
- Each chapter must have at least 1 learning objective
- Content sections must flow logically from theory to application
- Code examples must be executable and produce expected output

### Content Section Validation
- Section type must be one of the defined enum values
- Content must be in valid Markdown format
- Learning outcome must be specific and measurable
- Duration estimate must be realistic (1-45 minutes)

### Exercise Validation
- Exercise type must be one of the defined enum values
- Difficulty must match the target audience level
- Estimated time must be realistic
- Validation criteria must be objective and clear

## State Transitions

### Content Development States
- **Draft**: Initial content creation
- **Review**: Peer review in progress
- **Revision**: Changes being made based on feedback
- **Approved**: Ready for publication
- **Published**: Available to students
- **Archived**: No longer maintained

### Module Progression States
- **Planned**: Module structure defined
- **In Development**: Content being created
- **In Review**: Content under review
- **Completed**: Module ready for students
- **Published**: Module available in course

## Constraints

### Content Constraints
- All content must be accessible to students with Python, basic AI/ML, and Linux fundamentals
- Code examples must be tested and verified before publication
- All external links must be validated and monitored
- Diagrams must include accessibility descriptions

### Technical Constraints
- All code examples must work with the specified technology stack
- Content must be compatible with Docusaurus documentation framework
- Files must follow GitHub Pages deployment requirements
- All dependencies must be documented and versioned appropriately