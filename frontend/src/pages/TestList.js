import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getAllTests } from '../services/api';
import { Clock, Users, BookOpen, Play, AlertCircle, Loader } from 'lucide-react';

const TestList = () => {
  const navigate = useNavigate();
  const [tests, setTests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadTests();
  }, []);

  const loadTests = async () => {
    try {
      const response = await getAllTests();
      if (response.data.success) {
        setTests(response.data.tests);
      } else {
        setError('Error loading tests');
      }
    } catch (error) {
      console.error('Error loading tests:', error);
      setError('Error loading tests');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const startTest = (testId) => {
    console.log('=== TestList startTest ===');
    console.log('testId:', testId);
    console.log('testId type:', typeof testId);
    console.log('Navigating to:', `/test/${testId}`);
    navigate(`/test/${testId}`);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader className="w-12 h-12 text-blue-600 mx-auto mb-4 animate-spin" />
          <p className="text-gray-600">Loading available tests...</p>
        </div>
      </div>
    );
  }

  if (error) {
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

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Available Tests</h1>
          <p className="text-gray-600">Select a test to begin your assessment</p>
        </div>

        {/* Tests Grid */}
        {tests.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <BookOpen className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h2 className="text-xl font-semibold text-gray-900 mb-2">No Tests Available</h2>
            <p className="text-gray-600 mb-6">
              There are currently no tests available. Please check back later or contact your instructor.
            </p>
            <button
              onClick={() => navigate('/')}
              className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
            >
              Back to Home
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {tests.map((test) => (
              <div key={test._id} className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200">
                <div className="p-6">
                  {/* Test Header */}
                  <div className="mb-4">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2 line-clamp-2">
                      {test.title}
                    </h3>
                    {test.subject && (
                      <div className="flex items-center text-sm text-gray-600 mb-2">
                        <BookOpen className="w-4 h-4 mr-1" />
                        <span>{test.subject}</span>
                      </div>
                    )}
                  </div>

                  {/* Test Description */}
                  {test.description && (
                    <p className="text-gray-600 text-sm mb-4 line-clamp-3">
                      {test.description}
                    </p>
                  )}

                  {/* Test Details */}
                  <div className="space-y-2 mb-6">
                    <div className="flex items-center justify-between text-sm">
                      <div className="flex items-center text-gray-600">
                        <Clock className="w-4 h-4 mr-1" />
                        <span>Duration</span>
                      </div>
                      <span className="font-medium text-gray-900">
                        {test.duration_minutes} minutes
                      </span>
                    </div>
                    
                    <div className="flex items-center justify-between text-sm">
                      <div className="flex items-center text-gray-600">
                        <Users className="w-4 h-4 mr-1" />
                        <span>Questions</span>
                      </div>
                      <span className="font-medium text-gray-900">
                        {test.questions.length} questions
                      </span>
                    </div>
                    
                    <div className="flex items-center justify-between text-sm">
                      <div className="flex items-center text-gray-600">
                        <span>Total Marks</span>
                      </div>
                      <span className="font-medium text-gray-900">
                        {test.total_marks} marks
                      </span>
                    </div>
                  </div>

                  {/* Test Info Footer */}
                  <div className="text-xs text-gray-400 mb-4">
                    Created: {formatDate(test.created_at)}
                  </div>

                  {/* Start Test Button */}
                  <button
                    onClick={() => startTest(test._id)}
                    className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition-colors duration-200 flex items-center justify-center space-x-2"
                  >
                    <Play className="w-4 h-4" />
                    <span>Start Test</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Instructions */}
        {tests.length > 0 && (
          <div className="mt-12 bg-blue-50 border border-blue-200 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-blue-900 mb-3">Test Instructions</h3>
            <div className="text-blue-800 space-y-2">
              <p>• Read each question carefully before answering</p>
              <p>• You will have a limited time to complete the test</p>
              <p>• Your answers will be automatically evaluated using AI</p>
              <p>• Make sure you have a stable internet connection</p>
              <p>• You cannot pause or restart the test once started</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default TestList;
