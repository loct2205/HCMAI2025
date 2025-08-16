import React, { useState } from 'react';
import { Image, Send, Loader2 } from 'lucide-react';
import toast from 'react-hot-toast';

const TextToImage = () => {
  const [text, setText] = useState('');
  const [aiProvider, setAiProvider] = useState('openai');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!text.trim()) {
      toast.error('Please enter a text description');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('/api/text2image', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: text,
          ai_provider: aiProvider
        }),
      });

      const data = await response.json();
      
      if (data.status === 'success') {
        setResult(data);
        toast.success('Image generated successfully!');
      } else {
        toast.error(data.message || 'Failed to generate image');
      }
    } catch (error) {
      toast.error('Error generating image');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="card">
        <div className="card-header">
          <div className="flex items-center">
            <Image className="h-6 w-6 text-primary-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">Text to Image Generation</h2>
          </div>
          <p className="mt-1 text-sm text-gray-600">
            Generate images from text descriptions using AI models
          </p>
        </div>
        
        <div className="card-body">
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Text Input */}
            <div>
              <label htmlFor="text" className="block text-sm font-medium text-gray-700 mb-2">
                Text Description
              </label>
              <textarea
                id="text"
                rows={4}
                className="input"
                placeholder="Describe the image you want to generate..."
                value={text}
                onChange={(e) => setText(e.target.value)}
                disabled={loading}
              />
            </div>

            {/* AI Provider Selection */}
            <div>
              <label htmlFor="provider" className="block text-sm font-medium text-gray-700 mb-2">
                AI Provider
              </label>
              <select
                id="provider"
                className="input"
                value={aiProvider}
                onChange={(e) => setAiProvider(e.target.value)}
                disabled={loading}
              >
                <option value="openai">OpenAI (DALL-E 3)</option>
                <option value="gemini">Google Gemini</option>
              </select>
            </div>

            {/* Submit Button */}
            <div>
              <button
                type="submit"
                disabled={loading || !text.trim()}
                className="btn-primary w-full"
              >
                {loading ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    <Send className="h-4 w-4 mr-2" />
                    Generate Image
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      </div>

      {/* Result */}
      {result && (
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900">Generated Image</h3>
            <div className="flex items-center space-x-4 text-sm text-gray-500">
              <span>Query ID: {result.query_id}</span>
              <span>Processing Time: {result.processing_time?.toFixed(2)}s</span>
            </div>
          </div>
          <div className="card-body">
            {result.image_url && (
              <div className="text-center">
                <img
                  src={result.image_url}
                  alt="Generated"
                  className="mx-auto max-w-full h-auto rounded-lg shadow-lg"
                />
                <div className="mt-4">
                  <a
                    href={result.image_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="btn-secondary"
                  >
                    Open Full Size
                  </a>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default TextToImage; 