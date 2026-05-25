import { useEffect, useRef, useState } from 'react';

const VoiceWakeUp = ({ onWakeUp, isListening, onVoiceStatusChange }) => {
  const recognitionRef = useRef(null);
  const isWakeWordDetectedRef = useRef(false);
  const isProcessingRef = useRef(false);
  const collectedSpeechRef = useRef('');
  const lastProcessedTextRef = useRef(''); // 记录最后处理的文本，避免重复
  const [hasPermission, setHasPermission] = useState(false);
  const isRecognitionRunning = useRef(false);
  const restartTimeoutRef = useRef(null);
  const [isComponentMounted, setIsComponentMounted] = useState(true); // 跟踪组件是否挂载

  // 辅助函数：安全启动识别
  const safeStartRecognition = () => {
    if (!recognitionRef.current || isRecognitionRunning.current || !isListening || !hasPermission || !isComponentMounted) {
      return;
    }

    try {
      recognitionRef.current.start();
      isRecognitionRunning.current = true;
    } catch (err) {
      if (err.name === 'InvalidStateError') {
        console.warn('识别已在运行中，跳过启动');
        isRecognitionRunning.current = true;
      } else {
        console.error('启动语音识别失败:', err);
      }
    }
  };

  // 辅助函数：安全停止识别
  const safeStopRecognition = () => {
    if (!recognitionRef.current || !isRecognitionRunning.current) {
      return;
    }

    try {
      recognitionRef.current.stop();
      isRecognitionRunning.current = false;
    } catch (err) {
      console.error('停止语音识别失败:', err);
    }
  };

  useEffect(() => {
    // 检查浏览器支持
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      console.error('浏览器不支持语音识别功能');
      alert('您的浏览器不支持语音识别功能，请使用支持的浏览器（如Chrome）');
      return;
    }

    // 检查麦克风权限
    const checkMicrophonePermission = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        // 停止流，因为我们只是检查权限
        stream.getTracks().forEach(track => track.stop());
        setHasPermission(true);
      } catch (err) {
        console.error('无法获取麦克风权限:', err);
        setHasPermission(false);
        alert('需要麦克风权限才能使用语音功能，请允许浏览器访问麦克风');
      }
    };

    checkMicrophonePermission();

    return () => {
      setIsComponentMounted(false);
      // 清理重启超时
      if (restartTimeoutRef.current) {
        clearTimeout(restartTimeoutRef.current);
      }
    };
  }, []);

  useEffect(() => {
    if (!hasPermission) return;

    // 初始化语音识别
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();

    recognition.continuous = true; // 保持连续监听
    recognition.interimResults = true; // 获取临时结果
    recognition.lang = 'zh-CN'; // 设置语言为中文

    recognition.onresult = (event) => {
      let finalTranscript = '';
      let interimTranscript = '';

      // 处理所有结果
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalTranscript += transcript;
        } else {
          interimTranscript += transcript;
        }
      }

      // 在临时结果中检查唤醒词（用于即时响应）
      if (!isWakeWordDetectedRef.current && !isProcessingRef.current) {
        const lowerInterim = interimTranscript.toLowerCase();
        if (lowerInterim.includes('哈基米')) {
          // 检测到唤醒词，开始收集唤醒词之后的语音
          isWakeWordDetectedRef.current = true;
          isProcessingRef.current = true;

          // 提取唤醒词后的文本
          const wakeWordIndex = lowerInterim.indexOf('哈基米');
          const textAfterWakeWord = interimTranscript.substring(wakeWordIndex + 3).trim();
          collectedSpeechRef.current = textAfterWakeWord;
          lastProcessedTextRef.current = textAfterWakeWord; // 记录处理的文本

          // 通知父组件语音已激活
          if (onVoiceStatusChange) {
            onVoiceStatusChange(true);
          }
        }
      }
      // 如果已检测到唤醒词，收集语音
      else if (isWakeWordDetectedRef.current && isProcessingRef.current) {
        if (finalTranscript) {
          // 处理最终转录结果
          // 检查是否是上次处理过的文本
          if (finalTranscript !== lastProcessedTextRef.current) {
            // 将最终转录追加到已收集的语音中，但避免重复
            if (!collectedSpeechRef.current.endsWith(finalTranscript)) {
              collectedSpeechRef.current += finalTranscript;
            }
            lastProcessedTextRef.current = finalTranscript; // 更新最后处理的文本
          }

          // 检查是否再次说出了唤醒词，如果是，则不要结束收集
          const lowerFinal = finalTranscript.toLowerCase();
          if (!lowerFinal.includes('哈基米')) {
            // 将收集的语音发送给父组件
            const speechToReturn = collectedSpeechRef.current.trim();
            if (speechToReturn && speechToReturn !== lastProcessedTextRef.current) {
              onWakeUp(speechToReturn);
              lastProcessedTextRef.current = speechToReturn; // 更新最后处理的文本
            }

            // 重置状态以监听下一个唤醒词
            isWakeWordDetectedRef.current = false;
            isProcessingRef.current = false;
            collectedSpeechRef.current = '';

            // 通知父组件语音已停止激活
            if (onVoiceStatusChange) {
              onVoiceStatusChange(false);
            }
          } else {
            // 如果最终结果中再次出现唤醒词，从收集的语音中删除唤醒词部分
            const wakeWordIndex = lowerFinal.indexOf('哈基米');
            const afterWakeWord = finalTranscript.substring(wakeWordIndex + 3);
            collectedSpeechRef.current = collectedSpeechRef.current.substring(0, collectedSpeechRef.current.length - finalTranscript.length) + afterWakeWord;
            lastProcessedTextRef.current = afterWakeWord; // 更新最后处理的文本
          }
        } else {
          // 更新临时结果但不发送
          const lowerInterim = interimTranscript.toLowerCase();
          if (!lowerInterim.includes('哈基米')) {
            // 对于中间结果，仅添加到收集语音中，避免重复
            if (!collectedSpeechRef.current.includes(interimTranscript) && interimTranscript !== lastProcessedTextRef.current) {
              collectedSpeechRef.current += interimTranscript;
              lastProcessedTextRef.current = interimTranscript; // 更新最后处理的文本
            }
          }
        }
      }
      // 如果尚未检测到唤醒词，在最终结果中检查
      else if (!isWakeWordDetectedRef.current && !isProcessingRef.current && finalTranscript) {
        const lowerFinal = finalTranscript.toLowerCase();
        if (lowerFinal.includes('哈基米')) {
          isWakeWordDetectedRef.current = true;
          isProcessingRef.current = true;

          // 提取唤醒词后的内容
          const wakeWordIndex = lowerFinal.indexOf('哈基米');
          const textAfterWakeWord = finalTranscript.substring(wakeWordIndex + 3).trim();
          collectedSpeechRef.current = textAfterWakeWord;
          lastProcessedTextRef.current = textAfterWakeWord; // 记录处理的文本

          // 通知父组件语音已激活
          if (onVoiceStatusChange) {
            onVoiceStatusChange(true);
          }
        }
      }
    };

    recognition.onerror = (event) => {
      // 对于 'no-speech' 错误，不输出到控制台，这是正常的
      if (event.error !== 'no-speech') {
        console.error('语音识别错误:', event.error);
      }

      // 如果正在收集语音，先发送已收集的语音再重置
      if (isWakeWordDetectedRef.current && isProcessingRef.current && collectedSpeechRef.current) {
        const speechToReturn = collectedSpeechRef.current.trim();
        if (speechToReturn && speechToReturn !== lastProcessedTextRef.current) {
          onWakeUp(speechToReturn);
          lastProcessedTextRef.current = speechToReturn; // 更新最后处理的文本
        }

        // 重置状态
        isWakeWordDetectedRef.current = false;
        isProcessingRef.current = false;
        collectedSpeechRef.current = '';
        lastProcessedTextRef.current = ''; // 重置最后处理的文本

        // 通知父组件语音已停止激活
        if (onVoiceStatusChange) {
          onVoiceStatusChange(false);
        }
      } else {
        // 重置处理状态
        isProcessingRef.current = false;
      }

      // 清除之前的重启超时
      if (restartTimeoutRef.current) {
        clearTimeout(restartTimeoutRef.current);
      }

      // 对于 'no-speech' 错误，我们也需要重启识别，以继续监听
      if (isListening && isComponentMounted) {
        // 使用超时进行重启以避免立即重启冲突
        restartTimeoutRef.current = setTimeout(() => {
          if (isComponentMounted && isListening && hasPermission) {
            safeStartRecognition();
          }
        }, 1000);
      }
    };

    recognition.onend = () => {
      // 清除之前的重启超时
      if (restartTimeoutRef.current) {
        clearTimeout(restartTimeoutRef.current);
      }

      // 如果正在收集语音，先发送已收集的语音再重置
      if (isWakeWordDetectedRef.current && isProcessingRef.current && collectedSpeechRef.current) {
        const speechToReturn = collectedSpeechRef.current.trim();
        if (speechToReturn && speechToReturn !== lastProcessedTextRef.current) {
          onWakeUp(speechToReturn);
          lastProcessedTextRef.current = speechToReturn; // 更新最后处理的文本
        }

        // 重置状态
        isWakeWordDetectedRef.current = false;
        isProcessingRef.current = false;
        collectedSpeechRef.current = '';
        lastProcessedTextRef.current = ''; // 重置最后处理的文本

        // 通知父组件语音已停止激活
        if (onVoiceStatusChange) {
          onVoiceStatusChange(false);
        }
      }

      // 识别结束后，重置运行标志并稍后重启
      isRecognitionRunning.current = false;

      // 只有当组件仍然挂载且应该继续监听时才重启
      if (isComponentMounted && isListening) {
        restartTimeoutRef.current = setTimeout(() => {
          if (isComponentMounted && isListening && hasPermission) {
            safeStartRecognition();
          }
        }, 500);
      }
    };

    recognitionRef.current = recognition;

    // 初始启动
    if (isListening && hasPermission) {
      safeStartRecognition();
    }

    // 清理函数
    return () => {
      setIsComponentMounted(false);

      // 清除所有超时
      if (restartTimeoutRef.current) {
        clearTimeout(restartTimeoutRef.current);
      }

      // 停止识别
      safeStopRecognition();

      // 如果组件卸载时语音处于激活状态，通知父组件
      if (isWakeWordDetectedRef.current || isProcessingRef.current) {
        if (onVoiceStatusChange) {
          onVoiceStatusChange(false);
        }
      }

      // 重置最后处理的文本
      lastProcessedTextRef.current = '';
    };
  }, [hasPermission]); // 只在权限改变时初始化

  // 同步isListening变化
  useEffect(() => {
    if (!hasPermission || !recognitionRef.current) return;

    if (isListening) {
      // 如果应该监听且没有运行，则启动
      if (!isRecognitionRunning.current) {
        safeStartRecognition();
      }
    } else {
      // 如果不应该监听且正在运行，则停止
      if (isRecognitionRunning.current) {
        safeStopRecognition();

        // 通知父组件语音已停止激活
        if (onVoiceStatusChange) {
          onVoiceStatusChange(false);
        }
      }
    }
  }, [isListening, hasPermission]);

  return null; // 此组件不渲染任何内容
};

export default VoiceWakeUp;