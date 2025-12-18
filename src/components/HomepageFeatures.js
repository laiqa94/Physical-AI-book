import React from 'react';
import clsx from 'clsx';
import styles from './HomepageFeatures.module.css';

const FeatureList = [
  {
    title: '🤖 Advanced Robotics',
    description: (
      <>
        Master the fundamentals of humanoid robotics, motion planning, and control systems
        with cutting-edge techniques and real-world applications.
      </>
    ),
  },
  {
    title: '🧠 AI Integration',
    description: (
      <>
        Learn how artificial intelligence powers modern humanoid robots, from perception
        to decision making and human-robot interaction.
      </>
    ),
  },
  {
    title: '🚀 Practical Projects',
    description: (
      <>
        Build and deploy real robotics projects using ROS 2, simulation environments,
        and hardware integration techniques.
      </>
    ),
  },
];

function Feature({title, description}) {
  return (
    <div className={clsx('col col--4')}>
      <div className="text--center padding-horiz--md">
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
    </div>
  );
}

export default function HomepageFeatures() {
  return (
    <section className={styles.features}>
      <div className="container">
        <div className="row">
          {FeatureList.map((props, idx) => (
            <Feature key={idx} {...props} />
          ))}
        </div>
      </div>
    </section>
  );
}