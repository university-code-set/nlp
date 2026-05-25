import { useState, useEffect } from 'react';
import './VoiceInput.css';

const VoiceInput = ({ onIntentRecognized }) => {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [error, setError] = useState('');
  const [recognition, setRecognition] = useState(null);
  const [isSupported, setIsSupported] = useState(false);

  useEffect(() => {
    // Check if browser supports speech recognition
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (SpeechRecognition) {
      const recognitionInstance = new SpeechRecognition();
      recognitionInstance.continuous = false;
      recognitionInstance.interimResults = false;
      recognitionInstance.lang = 'zh-CN'; // Set language to Chinese
      
      recognitionInstance.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setTranscript(transcript);
        setIsListening(false);
        
        // Send the transcript to the parent component for intent recognition
        if (onIntentRecognized) {
          onIntentRecognized(transcript);
        }
      };
      
      recognitionInstance.onerror = (event) => {
        setError(`语音识别错误: ${event.error}`);
        setIsListening(false);
      };
      
      recognitionInstance.onend = () => {
        setIsListening(false);
      };
      
      setRecognition(recognitionInstance);
      setIsSupported(true);
    } else {
      setIsSupported(false);
      setError('您的浏览器不支持语音识别功能');
    }
    
    // Cleanup function
    return () => {
      if (recognition) {
        recognition.stop();
      }
    };
  }, []);

  const startListening = () => {
    if (recognition) {
      setTranscript('');
      setError('');
      recognition.start();
      setIsListening(true);
    }
  };

  const stopListening = () => {
    if (recognition) {
      recognition.stop();
      setIsListening(false);
    }
  };

  if (!isSupported) {
    return (
      <div className="voice-input-container">
        <div className="voice-not-supported">
          <p>您的浏览器不支持语音识别功能。请使用Chrome浏览器或其他支持Web Speech API的浏览器。</p>
        </div>
      </div>
    );
  }

  return (
    <div className="voice-input-container">
      <button 
        className={`voice-btn ${isListening ? 'listening' : ''}`}
        onClick={isListening ? stopListening : startListening}
        disabled={!isSupported}
        title={isListening ? '点击停止录音' : '点击开始录音'}
      >
        {isListening ? (
          <>
            <span className="recording-dot"></span>
            {' '}录制中
          </>
        ) : (
          '🎤 语音'
        )}
      </button>
      
      {transcript && (
        <div className="transcript-display">
          {transcript}
        </div>
      )}
      
      {error && (
        <div className="error-message">
          {error}
        </div>
      )}
    </div>
  );
};

export default VoiceInput;