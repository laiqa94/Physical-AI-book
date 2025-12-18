import React from 'react';
import Chatbot from './Chatbot';

function Root({ children }) {
  return (
    <>
      {children}
      <Chatbot />
    </>
  );
}

export default Root;