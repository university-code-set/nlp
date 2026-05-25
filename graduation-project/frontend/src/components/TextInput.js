import { useState } from 'react';
import './TextInput.css';

const TextInput = ({ onIntentRecognized }) => {
  const [inputText, setInputText] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (!inputText.trim()) {
      setError('请输入您的指令');
      return;
    }
    
    setIsProcessing(true);
    setError('');
    
    // Simulate processing delay
    setTimeout(() => {
      // Send the text to the parent component for intent recognition
      if (onIntentRecognized) {
        onIntentRecognized(inputText);
      }
      
      setInputText('');
      setIsProcessing(false);
    }, 500);
  };

  return (
    <div className="text-input-container">
      <form onSubmit={handleSubmit} className="text-input-form">
        <div className="input-with-button">
          <input
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="输入指令，如：下一段、重复播放、神经网络..."
            className="text-input-field"
          />
          
          <button 
            type="submit" 
            className="submit-btn"
            disabled={isProcessing || !inputText.trim()}
          >
            {isProcessing ? '...' : '发送'}
          </button>
        </div>
        
        {error && (
          <div className="error-message">
            {error}
          </div>
        )}
      </form>
    </div>
  );
};

export default TextInput;