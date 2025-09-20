import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getTest, submitTestAnswers } from '../services/api';
import { Clock, CheckCircle, AlertCircle, BookOpen, User } from 'lucide-react';

const StudentTest = () => {
  const { testId } = useParams();
  const navigate = useNavigate();
  
  const [test, setTest] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [timeLeft, setTimeLeft] = useState(0);
  const [answers, setAnswers] = useState({});
  const [studentInfo, setStudentInfo] = useState({
    student_id: '',
    student_name: ''
  });
  const [showResults, setShowResults] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    console.log('=== StudentTest useEffect ===');
    console.log('testId from useParams:', testId);
    console.log('testId type:', typeof testId);
    console.log('testId length:', testId?.length);
    loadTest();
  }, [testId]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (test && test.duration_minutes > 0) {
      setTimeLeft(test.duration_minutes * 60); // Convert to seconds
    }
  }, [test]);

  useEffect(() => {
    if (timeLeft > 0) {
      const timer = setTimeout(() => {
        setTimeLeft(timeLeft - 1);
      }, 1000);
      return () => clearTimeout(timer);
    } else if (timeLeft === 0 && test) {
      // Auto submit when time is up
      handleSubmit();
    }
  }, [timeLeft, test]); // eslint-disable-line react-hooks/exhaustive-deps

  const loadTest = async () => {
    try {
      console.log('=== LOADING TEST DEBUG ===');
      console.log('Test ID from URL:', testId);
      console.log('Test ID type:', typeof testId);
      
      if (!testId) {
        console.error('No test ID provided');
        setError('No test ID provided');
        setLoading(false);
        return;
      }
      
      console.log('Calling getTest API...');
      const response = await getTest(testId);
      console.log('Raw response:', response);
      console.log('Response status:', response.status);
      console.log('Response data:', response.data);
      
      if (response.data && response.data.success) {
        setTest(response.data.test);
        console.log('✅ Test loaded successfully:', response.data.test);
      } else {
        console.error('❌ Test load failed:', response.data?.message || 'Unknown error');
        setError(response.data?.message || 'Test not found');
      }
    } catch (error) {
      console.error('❌ Exception in loadTest:', error);
      console.error('Error message:', error.message);
      console.error('Error response:', error.response);
      console.error('Error response data:', error.response?.data);
      console.error('Error response status:', error.response?.status);
      setError(`Error loading test: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerChange = (questionId, answer) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: answer
    }));
  };

  const handleStudentInfoChange = (e) => {
    const { name, value } = e.target;
    setStudentInfo(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async () => {
    if (!studentInfo.student_name.trim()) {
      setError('Please enter your name');
      return;
    }

    setSubmitting(true);
    setError('');

    try {
      const submissionData = {
        student_id: studentInfo.student_id || `student_${Date.now()}`,
        student_name: studentInfo.student_name,
        answers: answers
      };

      const response = await submitTestAnswers(testId, submissionData);
      if (response.data.success) {
        setResult(response.data.result);
        setShowResults(true);
      } else {
        setError(response.data.error || 'Error submitting test');
      }
    } catch (error) {
      console.error('Error submitting test:', error);
      setError('Error submitting test');
    } finally {
      setSubmitting(false);
    }
  };

  const formatTime = (seconds) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
      return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

  const getTimeColor = () => {
    if (timeLeft < 300) return 'text-red-600'; // Less than 5 minutes
    if (timeLeft < 900) return 'text-yellow-600'; // Less than 15 minutes
    return 'text-green-600';
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading test...</p>
        </div>
      </div>
    );
  }

  if (error && !test) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Error</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          <button
            onClick={() => navigate('/')}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
          >
            Go Home
          </button>
        </div>
      </div>
    );
  }

  if (showResults && result) {
    return (
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-white rounded-lg shadow-md p-8">
            <div className="text-center mb-8">
              <CheckCircle className="w-16 h-16 text-green-500 mx-auto mb-4" />
              <h1 className="text-3xl font-bold text-gray-900 mb-2">Test Submitted Successfully!</h1>
              <p className="text-gray-600">Your answers have been evaluated using AI</p>
            </div>

            {/* Score Summary */}
            <div className="bg-gradient-to-r from-blue-50 to-green-50 rounded-lg p-6 mb-8">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-center">
                <div>
                  <div className="text-3xl font-bold text-blue-600">{result.total_score}</div>
                  <div className="text-sm text-gray-600">Your Score</div>
                </div>
                <div>
                  <div className="text-3xl font-bold text-gray-900">{result.max_score}</div>
                  <div className="text-sm text-gray-600">Total Marks</div>
                </div>
                <div>
                  <div className="text-3xl font-bold text-green-600">{result.percentage}%</div>
                  <div className="text-sm text-gray-600">Percentage</div>
                </div>
              </div>
            </div>

            {/* Detailed Results */}
            <div className="mb-8">
              <h2 className="text-xl font-semibold mb-4">Detailed Results</h2>
              <div className="space-y-4">
                {result.evaluation.question_results.map((qResult, index) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex justify-between items-start mb-3">
                      <h3 className="font-medium text-gray-900">
                        Question {index + 1}
                      </h3>
                      <div className="flex items-center space-x-2">
                        <span className={`px-2 py-1 rounded text-sm ${
                          qResult.is_correct ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                        }`}>
                          {qResult.earned_marks}/{qResult.max_marks} marks
                        </span>
                        <span className="text-sm text-gray-500">
                          {Math.round(qResult.similarity_score * 100)}% match
                        </span>
                      </div>
                    </div>
                    
                    <p className="text-gray-700 mb-3">{qResult.question_text}</p>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <h4 className="font-medium text-green-700 mb-1">Correct Answer:</h4>
                        <p className="text-sm text-gray-600 bg-green-50 p-2 rounded">
                          {qResult.correct_answer}
                        </p>
                      </div>
                      <div>
                        <h4 className="font-medium text-blue-700 mb-1">Your Answer:</h4>
                        <p className="text-sm text-gray-600 bg-blue-50 p-2 rounded">
                          {qResult.student_answer || 'No answer provided'}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="text-center">
              <button
                onClick={() => navigate('/')}
                className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
              >
                Back to Home
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{test.title}</h1>
              {test.subject && (
                <p className="text-gray-600 flex items-center mt-1">
                  <BookOpen className="w-4 h-4 mr-1" />
                  {test.subject}
                </p>
              )}
            </div>
            <div className={`text-right ${getTimeColor()}`}>
              <div className="flex items-center space-x-2">
                <Clock className="w-5 h-5" />
                <span className="text-xl font-mono">{formatTime(timeLeft)}</span>
              </div>
              <p className="text-sm text-gray-500">Time Remaining</p>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Student Information */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <h2 className="text-lg font-semibold mb-4 flex items-center">
            <User className="w-5 h-5 mr-2" />
            Student Information
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Full Name *
              </label>
              <input
                type="text"
                name="student_name"
                value={studentInfo.student_name}
                onChange={handleStudentInfoChange}
                required
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Enter your full name"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Student ID (Optional)
              </label>
              <input
                type="text"
                name="student_id"
                value={studentInfo.student_id}
                onChange={handleStudentInfoChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Enter your student ID"
              />
            </div>
          </div>
        </div>

        {/* Test Description */}
        {test.description && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-8">
            <h3 className="font-medium text-blue-900 mb-2">Instructions</h3>
            <p className="text-blue-800">{test.description}</p>
          </div>
        )}

        {/* Questions */}
        <div className="space-y-6">
          {test.questions.map((question, index) => (
            <div key={question.id} className="bg-white rounded-lg shadow-md p-6">
              <div className="flex justify-between items-start mb-4">
                <div className="flex items-center space-x-2">
                  <h3 className="text-lg font-semibold text-gray-900">
                    Question {index + 1}
                  </h3>
                  {question.type && (
                    <span className={`text-xs px-2 py-1 rounded ${
                      question.type === 'mcq' ? 'bg-green-100 text-green-800' :
                      question.type === 'long' ? 'bg-purple-100 text-purple-800' :
                      'bg-blue-100 text-blue-800'
                    }`}>
                      {question.type === 'mcq' ? 'MCQ' : 
                       question.type === 'long' ? 'Long Answer' : 'Short Answer'}
                    </span>
                  )}
                </div>
                <span className="bg-blue-100 text-blue-800 text-sm px-2 py-1 rounded">
                  {question.marks} mark{question.marks !== 1 ? 's' : ''}
                </span>
              </div>
              
              <p className="text-gray-700 mb-4">{question.question}</p>
              
              {/* MCQ Options */}
              {question.type === 'mcq' && question.options ? (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Select your answer:
                  </label>
                  <div className="space-y-2">
                    {question.options.map((option, optIndex) => (
                      <label key={optIndex} className="flex items-center space-x-2 cursor-pointer">
                        <input
                          type="radio"
                          name={`question_${question.id}`}
                          value={optIndex}
                          checked={answers[question.id] === optIndex.toString()}
                          onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                          className="text-blue-600"
                        />
                        <span className="w-6 text-sm font-medium">
                          {String.fromCharCode(65 + optIndex)}.
                        </span>
                        <span className="text-gray-700">{option}</span>
                      </label>
                    ))}
                  </div>
                </div>
              ) : (
                /* Short/Long Answer */
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Your Answer:
                  </label>
                  <textarea
                    value={answers[question.id] || ''}
                    onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                    rows={question.type === 'long' ? 6 : 4}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder={`Type your answer here${question.type === 'long' ? ' (detailed answer expected)' : ''}...`}
                  />
                </div>
              )}
            </div>
          ))}
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-100 border border-red-200 rounded-lg p-4 mt-6">
            <div className="flex items-center">
              <AlertCircle className="w-5 h-5 text-red-500 mr-2" />
              <p className="text-red-700">{error}</p>
            </div>
          </div>
        )}

        {/* Submit Button */}
        <div className="mt-8 text-center">
          <button
            onClick={handleSubmit}
            disabled={submitting || !studentInfo.student_name.trim()}
            className="bg-green-600 text-white px-8 py-3 rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2 mx-auto"
          >
            <CheckCircle className="w-5 h-5" />
            <span>{submitting ? 'Submitting...' : 'Submit Test'}</span>
          </button>
        </div>
      </div>
    </div>
  );
};

export default StudentTest;
