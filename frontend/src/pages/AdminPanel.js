import React, { useState, useEffect } from 'react';
import { createTest, getAllTests, generateQuestionsAdmin } from '../services/api';
import { Plus, Save, Edit, Trash2, Eye, Clock, Users, BookOpen, Sparkles, Upload, FileText } from 'lucide-react';

const AdminPanel = () => {
  const [tests, setTests] = useState([]);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [showAIGenerator, setShowAIGenerator] = useState(false);
  const [loading, setLoading] = useState(false);
  const [aiLoading, setAiLoading] = useState(false);
  const [message, setMessage] = useState('');
  
  // Form state
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    subject: '',
    total_marks: 0,
    duration_minutes: 60,
    questions: []
  });
  
  const [currentQuestion, setCurrentQuestion] = useState({
    question: '',
    correct_answer: '',
    marks: 1,
    type: 'short', // 'short', 'long', 'mcq'
    options: ['', '', '', ''], // For MCQ questions
    correct_option: 0 // Index of correct option for MCQ
  });

  // AI Generator state
  const [aiFormData, setAiFormData] = useState({
    topic: '',
    subject: '',
    difficulty: 'medium', // 'easy', 'medium', 'hard'
    questionCount: 5,
    duration: 10,
    questionTypes: {
      mcq: 3,
      short: 1,
      long: 1
    },
    uploadedFile: null,
    textContent: ''
  });

  useEffect(() => {
    loadTests();
  }, []);

  const loadTests = async () => {
    try {
      const response = await getAllTests();
      if (response.data.success) {
        setTests(response.data.tests);
      }
    } catch (error) {
      console.error('Error loading tests:', error);
      setMessage('Error loading tests');
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleQuestionTypeChange = (type) => {
    setCurrentQuestion(prev => ({
      ...prev,
      type: type,
      options: type === 'mcq' ? ['', '', '', ''] : [],
      correct_option: 0
    }));
  };

  const handleOptionChange = (index, value) => {
    setCurrentQuestion(prev => ({
      ...prev,
      options: prev.options.map((option, i) => i === index ? value : option)
    }));
  };

  const handleCorrectOptionChange = (index) => {
    setCurrentQuestion(prev => ({
      ...prev,
      correct_option: index
    }));
  };

  // AI Generator functions
  const handleAiInputChange = (e) => {
    const { name, value } = e.target;
    setAiFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleAiQuestionTypeChange = (type, value) => {
    setAiFormData(prev => ({
      ...prev,
      questionTypes: {
        ...prev.questionTypes,
        [type]: parseInt(value) || 0
      }
    }));
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      setAiFormData(prev => ({
        ...prev,
        uploadedFile: file
      }));
    }
  };

  const generateAITest = async () => {
    if (!aiFormData.topic.trim() && !aiFormData.textContent.trim() && !aiFormData.uploadedFile) {
      setMessage('Please provide a topic, text content, or upload a file');
      return;
    }

    setAiLoading(true);
    setMessage('');

    try {
      const formData = new FormData();
      formData.append('topic', aiFormData.topic);
      formData.append('subject', aiFormData.subject);
      formData.append('difficulty', aiFormData.difficulty);
      formData.append('question_count', aiFormData.questionCount);
      formData.append('duration', aiFormData.duration);
      formData.append('question_types', JSON.stringify(aiFormData.questionTypes));
      formData.append('text_content', aiFormData.textContent);
      
      if (aiFormData.uploadedFile) {
        formData.append('file', aiFormData.uploadedFile);
      }

      const response = await generateQuestionsAdmin(formData);
      
      if (response.data.success) {
        // Convert AI generated questions to our format
        const generatedQuestions = response.data.questions.map((q, index) => ({
          id: `ai_q_${index + 1}`,
          question: q.question,
          correct_answer: q.correct_answer,
          marks: q.marks || 1,
          type: q.type || 'short',
          options: q.options || [],
          correct_option: q.correct_option || 0
        }));

        // Add to current form
        setFormData(prev => ({
          ...prev,
          questions: [...prev.questions, ...generatedQuestions],
          total_marks: prev.total_marks + generatedQuestions.reduce((sum, q) => sum + q.marks, 0)
        }));

        // Auto-create a test so it appears immediately in the list
        const autoTestPayload = {
          title: aiFormData.topic ? `${aiFormData.topic} - AI Test` : `AI Generated Test (${new Date().toLocaleString()})`,
          description: 'Auto-created from AI-Powered Test Generator',
          subject: aiFormData.subject || 'General',
          total_marks: generatedQuestions.reduce((sum, q) => sum + (q.marks || 0), 0),
          duration_minutes: aiFormData.duration || aiFormData.questionCount * 2 || 30,
          questions: generatedQuestions
        };

        try {
          const createResp = await createTest(autoTestPayload);
          if (createResp.data && createResp.data.success) {
            setMessage(`Successfully generated ${generatedQuestions.length} questions and saved as a test!`);
            // Refresh tests list so the new test shows up
            await loadTests();
          } else {
            setMessage(`Generated ${generatedQuestions.length} questions, but saving test failed.`);
          }
        } catch (e) {
          console.error('Auto-create test failed:', e);
          setMessage(`Generated ${generatedQuestions.length} questions, but saving test failed.`);
        }

        setShowAIGenerator(false);
      } else {
        setMessage(response.data.message || 'Failed to generate questions');
      }
    } catch (error) {
      console.error('Error generating questions:', error);
      setMessage('Error generating questions. Please try again.');
    } finally {
      setAiLoading(false);
    }
  };

  const handleQuestionChange = (e) => {
    const { name, value } = e.target;
    setCurrentQuestion(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const addQuestion = () => {
    if (currentQuestion.question.trim()) {
      // Validate based on question type
      if (currentQuestion.type === 'mcq') {
        // For MCQ, check if all options are filled and correct option is selected
        if (currentQuestion.options.some(option => option.trim() === '')) {
          setMessage('Please fill all MCQ options');
          return;
        }
        if (currentQuestion.options[currentQuestion.correct_option].trim() === '') {
          setMessage('Please select a correct option');
          return;
        }
      } else {
        // For short/long answer, check if correct answer is provided
        if (!currentQuestion.correct_answer.trim()) {
          setMessage('Please provide the correct answer');
          return;
        }
      }

      const newQuestion = {
        ...currentQuestion,
        id: `q_${formData.questions.length + 1}`,
        marks: parseInt(currentQuestion.marks) || 1
      };
      
      setFormData(prev => ({
        ...prev,
        questions: [...prev.questions, newQuestion],
        total_marks: prev.total_marks + newQuestion.marks
      }));
      
      setCurrentQuestion({
        question: '',
        correct_answer: '',
        marks: 1,
        type: 'short',
        options: ['', '', '', ''],
        correct_option: 0
      });
      
      setMessage('');
    }
  };

  const removeQuestion = (index) => {
    const questionToRemove = formData.questions[index];
    setFormData(prev => ({
      ...prev,
      questions: prev.questions.filter((_, i) => i !== index),
      total_marks: prev.total_marks - questionToRemove.marks
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (formData.questions.length === 0) {
      setMessage('Please add at least one question');
      return;
    }

    setLoading(true);
    try {
      const response = await createTest(formData);
      if (response.data.success) {
        setMessage('Test created successfully!');
        setShowCreateForm(false);
        setFormData({
          title: '',
          description: '',
          subject: '',
          total_marks: 0,
          duration_minutes: 60,
          questions: []
        });
        loadTests();
      } else {
        setMessage(response.data.error || 'Error creating test');
      }
    } catch (error) {
      console.error('Error creating test:', error);
      setMessage('Error creating test');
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

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Admin Panel</h1>
          <p className="text-gray-600">Create and manage tests for students</p>
        </div>

        {/* Message */}
        {message && (
          <div className={`mb-6 p-4 rounded-lg ${
            message.includes('success') ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
          }`}>
            {message}
          </div>
        )}

        {/* Action Buttons */}
        <div className="mb-6 flex justify-between items-center">
          <div className="flex space-x-4">
            <button
              onClick={() => setShowCreateForm(!showCreateForm)}
              className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center space-x-2"
            >
              <Plus className="w-5 h-5" />
              <span>Create New Test</span>
            </button>
            <button
              onClick={() => setShowAIGenerator(!showAIGenerator)}
              className="bg-purple-600 text-white px-4 py-2 rounded-lg hover:bg-purple-700 flex items-center space-x-2"
            >
              <Sparkles className="w-5 h-5" />
              <span>AI Generator</span>
            </button>
          </div>
        </div>

        {/* AI Generator Form */}
        {showAIGenerator && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <Sparkles className="w-6 h-6 mr-2 text-purple-600" />
              AI-Powered Test Generator
            </h2>
            
            <div className="space-y-6">
              {/* Input Methods */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Topic Input */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Topic/Subject *
                  </label>
                  <input
                    type="text"
                    name="topic"
                    value={aiFormData.topic}
                    onChange={handleAiInputChange}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                    placeholder="e.g., Python Programming, Mathematics, History"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Subject Category
                  </label>
                  <input
                    type="text"
                    name="subject"
                    value={aiFormData.subject}
                    onChange={handleAiInputChange}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                    placeholder="e.g., Computer Science, Science, Literature"
                  />
                </div>
              </div>

              {/* Text Content */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Text Content (Optional)
                </label>
                <textarea
                  name="textContent"
                  value={aiFormData.textContent}
                  onChange={handleAiInputChange}
                  rows={4}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                  placeholder="Paste your study material, notes, or any text content here..."
                />
              </div>

              {/* File Upload */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Upload File (Optional)
                </label>
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
                  <input
                    type="file"
                    onChange={handleFileUpload}
                    accept=".pdf,.docx,.txt,.pptx"
                    className="hidden"
                    id="file-upload"
                  />
                  <label htmlFor="file-upload" className="cursor-pointer">
                    <Upload className="w-8 h-8 mx-auto text-gray-400 mb-2" />
                    <p className="text-sm text-gray-600">
                      Click to upload or drag and drop
                    </p>
                    <p className="text-xs text-gray-500 mt-1">
                      PDF, DOCX, TXT, PPTX files supported
                    </p>
                  </label>
                  {aiFormData.uploadedFile && (
                    <p className="text-sm text-green-600 mt-2">
                      ✓ {aiFormData.uploadedFile.name}
                    </p>
                  )}
                </div>
              </div>

              {/* Test Configuration */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Difficulty Level
                  </label>
                  <select
                    name="difficulty"
                    value={aiFormData.difficulty}
                    onChange={handleAiInputChange}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                  >
                    <option value="easy">Easy</option>
                    <option value="medium">Medium</option>
                    <option value="hard">Hard</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Total Questions
                  </label>
                  <input
                    type="number"
                    name="questionCount"
                    value={aiFormData.questionCount}
                    onChange={handleAiInputChange}
                    min="1"
                    max="20"
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Duration (minutes)
                  </label>
                  <input
                    type="number"
                    name="duration"
                    value={aiFormData.duration || aiFormData.questionCount * 2}
                    onChange={handleAiInputChange}
                    min="10"
                    max="180"
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                  />
                </div>
              </div>

              {/* Question Type Distribution */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Question Type Distribution
                </label>
                <div className="grid grid-cols-3 gap-4">
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">MCQ Questions</label>
                    <input
                      type="number"
                      value={aiFormData.questionTypes.mcq}
                      onChange={(e) => handleAiQuestionTypeChange('mcq', e.target.value)}
                      min="0"
                      max="10"
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">Short Answer</label>
                    <input
                      type="number"
                      value={aiFormData.questionTypes.short}
                      onChange={(e) => handleAiQuestionTypeChange('short', e.target.value)}
                      min="0"
                      max="10"
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-600 mb-1">Long Answer</label>
                    <input
                      type="number"
                      value={aiFormData.questionTypes.long}
                      onChange={(e) => handleAiQuestionTypeChange('long', e.target.value)}
                      min="0"
                      max="10"
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                    />
                  </div>
                </div>
              </div>

              {/* Generate Button */}
              <div className="flex justify-end space-x-4">
                <button
                  type="button"
                  onClick={() => setShowAIGenerator(false)}
                  className="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={generateAITest}
                  disabled={aiLoading}
                  className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
                >
                  {aiLoading ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Generating...</span>
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-4 h-4" />
                      <span>Generate Questions</span>
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Create Test Form */}
        {showCreateForm && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 className="text-xl font-semibold mb-4">Create New Test</h2>
            
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Basic Information */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Test Title *
                  </label>
                  <input
                    type="text"
                    name="title"
                    value={formData.title}
                    onChange={handleInputChange}
                    required
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="Enter test title"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Subject
                  </label>
                  <input
                    type="text"
                    name="subject"
                    value={formData.subject}
                    onChange={handleInputChange}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="e.g., Computer Science, Mathematics"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Description
                </label>
                <textarea
                  name="description"
                  value={formData.description}
                  onChange={handleInputChange}
                  rows={3}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Test description and instructions"
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Duration (minutes)
                  </label>
                  <input
                    type="number"
                    name="duration_minutes"
                    value={formData.duration_minutes}
                    onChange={handleInputChange}
                    min="1"
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Total Marks
                  </label>
                  <input
                    type="number"
                    value={formData.total_marks}
                    readOnly
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg bg-gray-100"
                  />
                </div>
              </div>

              {/* Questions Section */}
              <div>
                <h3 className="text-lg font-semibold mb-4">Questions</h3>
                
                {/* Add Question Form */}
                <div className="bg-gray-50 p-4 rounded-lg mb-4">
                  <div className="space-y-4">
                    {/* Question Type Selection */}
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Question Type *
                      </label>
                      <div className="flex space-x-4">
                        <label className="flex items-center">
                          <input
                            type="radio"
                            name="questionType"
                            value="short"
                            checked={currentQuestion.type === 'short'}
                            onChange={() => handleQuestionTypeChange('short')}
                            className="mr-2"
                          />
                          Short Answer
                        </label>
                        <label className="flex items-center">
                          <input
                            type="radio"
                            name="questionType"
                            value="long"
                            checked={currentQuestion.type === 'long'}
                            onChange={() => handleQuestionTypeChange('long')}
                            className="mr-2"
                          />
                          Long Answer
                        </label>
                        <label className="flex items-center">
                          <input
                            type="radio"
                            name="questionType"
                            value="mcq"
                            checked={currentQuestion.type === 'mcq'}
                            onChange={() => handleQuestionTypeChange('mcq')}
                            className="mr-2"
                          />
                          Multiple Choice (MCQ)
                        </label>
                      </div>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Question *
                      </label>
                      <textarea
                        name="question"
                        value={currentQuestion.question}
                        onChange={handleQuestionChange}
                        rows={2}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        placeholder="Enter the question"
                      />
                    </div>
                    
                    {/* MCQ Options */}
                    {currentQuestion.type === 'mcq' && (
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Options *
                        </label>
                        <div className="space-y-2">
                          {currentQuestion.options.map((option, index) => (
                            <div key={index} className="flex items-center space-x-2">
                              <input
                                type="radio"
                                name="correctOption"
                                checked={currentQuestion.correct_option === index}
                                onChange={() => handleCorrectOptionChange(index)}
                                className="text-green-600"
                              />
                              <span className="w-8 text-sm font-medium">
                                {String.fromCharCode(65 + index)}.
                              </span>
                              <input
                                type="text"
                                value={option}
                                onChange={(e) => handleOptionChange(index, e.target.value)}
                                className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                                placeholder={`Option ${String.fromCharCode(65 + index)}`}
                              />
                            </div>
                          ))}
                        </div>
                        <p className="text-sm text-gray-600 mt-2">
                          Select the radio button next to the correct answer
                        </p>
                      </div>
                    )}
                    
                    {/* Short/Long Answer */}
                    {currentQuestion.type !== 'mcq' && (
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Correct Answer *
                        </label>
                        <textarea
                          name="correct_answer"
                          value={currentQuestion.correct_answer}
                          onChange={handleQuestionChange}
                          rows={currentQuestion.type === 'long' ? 4 : 2}
                          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                          placeholder={`Enter the correct answer (${currentQuestion.type === 'long' ? 'detailed' : 'brief'})`}
                        />
                      </div>
                    )}
                    
                    <div className="flex items-center space-x-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Marks
                        </label>
                        <input
                          type="number"
                          name="marks"
                          value={currentQuestion.marks}
                          onChange={handleQuestionChange}
                          min="1"
                          className="w-20 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        />
                      </div>
                      
                      <button
                        type="button"
                        onClick={addQuestion}
                        className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 flex items-center space-x-2 mt-6"
                      >
                        <Plus className="w-4 h-4" />
                        <span>Add Question</span>
                      </button>
                    </div>
                  </div>
                </div>

                {/* Questions List */}
                {formData.questions.length > 0 && (
                  <div className="space-y-3">
                    <h4 className="font-medium">Added Questions ({formData.questions.length})</h4>
                    {formData.questions.map((question, index) => (
                      <div key={index} className="bg-white border border-gray-200 rounded-lg p-4">
                        <div className="flex justify-between items-start">
                          <div className="flex-1">
                            <div className="flex items-center space-x-2 mb-2">
                              <p className="font-medium text-gray-900">
                                Q{index + 1}: {question.question}
                              </p>
                              <span className={`inline-block text-xs px-2 py-1 rounded ${
                                question.type === 'mcq' ? 'bg-green-100 text-green-800' :
                                question.type === 'long' ? 'bg-purple-100 text-purple-800' :
                                'bg-blue-100 text-blue-800'
                              }`}>
                                {question.type === 'mcq' ? 'MCQ' : 
                                 question.type === 'long' ? 'Long Answer' : 'Short Answer'}
                              </span>
                            </div>
                            
                            {question.type === 'mcq' ? (
                              <div className="text-sm text-gray-600 mb-2">
                                <strong>Options:</strong>
                                <div className="mt-1 space-y-1">
                                  {question.options.map((option, optIndex) => (
                                    <div key={optIndex} className="flex items-center space-x-2">
                                      <span className="w-4 text-xs font-medium">
                                        {String.fromCharCode(65 + optIndex)}.
                                      </span>
                                      <span className={optIndex === question.correct_option ? 'text-green-600 font-medium' : ''}>
                                        {option}
                                        {optIndex === question.correct_option && ' ✓'}
                                      </span>
                                    </div>
                                  ))}
                                </div>
                              </div>
                            ) : (
                              <p className="text-sm text-gray-600 mb-2">
                                <strong>Answer:</strong> {question.correct_answer}
                              </p>
                            )}
                            
                            <span className="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">
                              {question.marks} mark{question.marks !== 1 ? 's' : ''}
                            </span>
                          </div>
                          <button
                            type="button"
                            onClick={() => removeQuestion(index)}
                            className="text-red-600 hover:text-red-800 ml-4"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Submit Button */}
              <div className="flex justify-end space-x-4">
                <button
                  type="button"
                  onClick={() => setShowCreateForm(false)}
                  className="px-6 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={loading || formData.questions.length === 0}
                  className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
                >
                  <Save className="w-4 h-4" />
                  <span>{loading ? 'Creating...' : 'Create Test'}</span>
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Tests List */}
        <div className="bg-white rounded-lg shadow-md">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-xl font-semibold">Created Tests</h2>
          </div>
          
          {tests.length === 0 ? (
            <div className="p-8 text-center text-gray-500">
              <BookOpen className="w-12 h-12 mx-auto mb-4 text-gray-300" />
              <p>No tests created yet. Create your first test to get started.</p>
            </div>
          ) : (
            <div className="divide-y divide-gray-200">
              {tests.map((test) => (
                <div key={test._id || test.id} className="p-6 hover:bg-gray-50">
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold text-gray-900 mb-2">
                        {test.title}
                      </h3>
                      {test.description && (
                        <p className="text-gray-600 mb-3">{test.description}</p>
                      )}
                      
                      <div className="flex items-center space-x-6 text-sm text-gray-500">
                        {test.subject && (
                          <div className="flex items-center space-x-1">
                            <BookOpen className="w-4 h-4" />
                            <span>{test.subject}</span>
                          </div>
                        )}
                        <div className="flex items-center space-x-1">
                          <Clock className="w-4 h-4" />
                          <span>{test.duration_minutes} min</span>
                        </div>
                        <div className="flex items-center space-x-1">
                          <Users className="w-4 h-4" />
                          <span>{(test.questions || []).length} questions</span>
                        </div>
                        <div className="flex items-center space-x-1">
                          <span className="font-medium">{test.total_marks} marks</span>
                        </div>
                      </div>
                      
                      <p className="text-xs text-gray-400 mt-2">
                        Created: {test.created_at ? formatDate(test.created_at) : (test.createdAt ? formatDate(test.createdAt) : 'N/A')}
                      </p>
                    </div>
                    
                    <div className="flex space-x-2 ml-4">
                      <button className="text-blue-600 hover:text-blue-800 p-2">
                        <Eye className="w-4 h-4" />
                      </button>
                      <button className="text-gray-600 hover:text-gray-800 p-2">
                        <Edit className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default AdminPanel;
