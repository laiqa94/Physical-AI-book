import React, { useState } from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import Chatbot from '@site/src/components/Chatbot';
import styles from './index.module.css';

function Navbar() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  return (
    <nav className={clsx(styles.navbar)}>
      <div className="container">
        <div className="navbar__inner">
          <Link className={clsx(styles.navbarBrand)} to="/">
            🤖 Humanoid Robotics
          </Link>
          <div className={clsx(styles.navbarItems)}>
            <Link className="navbar__item navbar__link" to="/book/introduction">
              Book
            </Link>
            <Link className="navbar__item navbar__link" to="/modules/module-1/intro">
              Courses
            </Link>
            <Link className="navbar__item navbar__link" to="/capstone/intro">
              Projects
            </Link>
            <Link className="button button--secondary" to="/book/introduction">
              Get Started
            </Link>
          </div>
          <button
            className={clsx(styles.hamburgerMenu)}
            onClick={() => setIsMenuOpen(!isMenuOpen)}
            aria-label="Toggle navigation menu"
          >
            ☰
          </button>
        </div>

        {isMenuOpen && (
          <div className="navbar-sidebar">
            <div className="navbar-sidebar__item menu__list">
              <Link className="menu__link" to="/book/introduction">
                Book
              </Link>
              <Link className="menu__link" to="/modules/module-1/intro">
                Courses
              </Link>
              <Link className="menu__link" to="/capstone/intro">
                Projects
              </Link>
              <Link className="menu__link menu__link--sublist" to="/book/introduction">
                Get Started
              </Link>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}

function HeroSection() {
  return (
    <section className={clsx(styles.futuristicHero)}>
      <div className={clsx(styles.heroContent)}>
        <div className={clsx(styles.badge)}>
          👉 🤖 Physical AI & Robotics Course
        </div>
        <h1 className={clsx(styles.heroTitle)}>
          Master Humanoid Robotics with ROS 2 & AI
        </h1>
        <p className={clsx(styles.heroSubtitle)}>
          Dive deep into the future of robotics with our comprehensive course covering advanced motion planning,
          control systems, and artificial intelligence integration. Perfect for beginners to advanced learners.
        </p>
        <div className={clsx(styles.heroButtons)}>
          <Link className={clsx(styles.heroButton)} to="/book/introduction">
            Start Learning Now
          </Link>
          <Link className={clsx(styles.heroButton, styles.secondary)} to="/intro/overview">
            Explore Content
          </Link>
        </div>
      </div>
    </section>
  );
}

function FeaturesSection() {
  const features = [
    {
      icon: '🤖',
      title: 'Advanced Robotics',
      description: 'Master the fundamentals of humanoid robotics, motion planning, and control systems with cutting-edge techniques and real-world applications.'
    },
    {
      icon: '🧠',
      title: 'AI Integration',
      description: 'Learn how artificial intelligence powers modern humanoid robots, from perception to decision making and human-robot interaction.'
    },
    {
      icon: '🚀',
      title: 'Practical Projects',
      description: 'Build and deploy real robotics projects using ROS 2, simulation environments, and hardware integration techniques.'
    },
    {
      icon: '🌐',
      title: 'ROS 2 Ecosystem',
      description: 'Deep dive into the Robot Operating System 2 framework with hands-on exercises and real-world robot applications.'
    },
    {
      icon: '🔬',
      title: 'Research & Innovation',
      description: 'Explore cutting-edge research in physical AI, embodied intelligence, and next-generation robotics technologies.'
    },
    {
      icon: '🎓',
      title: 'Certification',
      description: 'Earn industry-recognized certificates upon completion of modules and capstone projects.'
    }
  ];

  return (
    <section className={clsx(styles.featuresSection)}>
      <div className="container">
        <h2 className="text--center" style={{color: 'white', fontSize: '2.5rem', marginBottom: '4rem'}}>
          Why Learn with Us?
        </h2>
        <div className={clsx(styles.featuresGrid)}>
          {features.map((feature, index) => (
            <div key={index} className={clsx(styles.featureCard)}>
              <div className={clsx(styles.featureIcon)}>{feature.icon}</div>
              <h3 className={clsx(styles.featureTitle)}>{feature.title}</h3>
              <p className={clsx(styles.featureDescription)}>{feature.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function CTASection() {
  return (
    <section style={{
      background: 'linear-gradient(135deg, #0077ff 0%, #00d4ff 100%)',
      padding: '4rem 0',
      textAlign: 'center'
    }}>
      <div className="container">
        <h2 style={{color: 'white', fontSize: '2.5rem', marginBottom: '1.5rem'}}>
          Ready to Start Your Robotics Journey?
        </h2>
        <p style={{color: 'rgba(255, 255, 255, 0.9)', fontSize: '1.2rem', marginBottom: '2rem', maxWidth: '600px', margin: '0 auto 2rem'}}>
          Join thousands of students and professionals learning the future of robotics with our comprehensive curriculum.
        </p>
        <Link className={clsx(styles.heroButton)} to="/book/introduction" style={{background: 'white', color: '#0077ff'}}>
          Begin Your Learning Path
        </Link>
      </div>
    </section>
  );
}

export default function Home() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title={`Welcome to ${siteConfig.title}`}
      description="A comprehensive guide to embodied intelligence and humanoid robotics">
      <Navbar />
      <HeroSection />
      <FeaturesSection />
      <CTASection />
    </Layout>
  );
}