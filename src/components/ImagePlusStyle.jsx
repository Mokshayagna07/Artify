import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useGallery } from '../context/GalleryContext';
import { showcaseImages } from '../assets/images';
import '../css/ImagePlusStyle.css';

const ImagePlusStyle = () => {
    const [stylePrompt, setStylePrompt] = useState('');
    const [selectedImage, setSelectedImage] = useState(null);
    const [isGenerating, setIsGenerating] = useState(false);
    const [resultImage, setResultImage] = useState(null);
    const [styleStrength, setStyleStrength] = useState(0.40);

    const { addImageToGallery } = useGallery();
    const navigate = useNavigate();

    // ----------------------------------------------------------------
    // BACKEND CONFIGURATION
    // ----------------------------------------------------------------
    const API_URL = "http://localhost:8000";
    // ----------------------------------------------------------------

    const handleImageUpload = (event) => {
        const file = event.target.files[0];
        if (file) {
            setSelectedImage(URL.createObjectURL(file));
            setResultImage(null); // Reset result on new upload
        }
    };

    const handleGenerate = async () => {
        if (!selectedImage) {
            alert('Please upload an image first.');
            return;
        }

        if (!stylePrompt.trim()) {
            alert('Please describe the style you want.');
            return;
        }

        setIsGenerating(true);

        try {
            // Fetch blob from the object URL to convert to base64
            const blob = await fetch(selectedImage).then(r => r.blob());
            const reader = new FileReader();

            reader.onloadend = async () => {
                const base64data = reader.result.split(',')[1];

                try {
                    console.log(`📡 Sending to: ${API_URL}/style-transfer`);
                    const response = await fetch(`${API_URL}/style-transfer`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            image: base64data,
                            style: stylePrompt,
                            prompt: stylePrompt, // Send style as prompt guidance
                            strength: styleStrength
                        })
                    });

                    if (!response.ok) {
                        throw new Error('Backend error or endpoint not found');
                    }

                    const data = await response.json();
                    setResultImage(data.image_url);

                    // Add to Gallery
                    addImageToGallery({
                        src: data.image_url,
                        label: `Styled: ${stylePrompt.substring(0, 20)}...`,
                        prompt: stylePrompt,
                        style: 'Custom Style Transfer',
                        timestamp: Date.now()
                    });

                } catch (error) {
                    console.error('Generation failed:', error);
                    alert(`Generation failed: ${error.message}`);
                    setResultImage(null);
                } finally {
                    setIsGenerating(false);
                }
            };

            reader.readAsDataURL(blob);

        } catch (error) {
            console.error('Error processing image:', error);
            setIsGenerating(false);
        }
    };

    const handleDownload = () => {
        if (resultImage) {
            const link = document.createElement('a');
            link.href = resultImage;
            link.download = `artify-style-${Date.now()}.png`;
            link.click();
        }
    };

    return (
        <div className="image-plus-style-container">
            <div className="ips-glass-card">

                {/* LEFT PANEL: UPLOAD & PREVIEW */}
                <div className="ips-left-panel">
                    <div className="ips-title">
                        <span>1. Upload Image</span>
                    </div>

                    <div className="upload-area-container">
                        <input
                            type="file"
                            id="image-input"
                            accept="image/*"
                            onChange={handleImageUpload}
                            hidden
                            disabled={isGenerating}
                        />
                        <label htmlFor="image-input" className="upload-label">
                            {selectedImage ? (
                                <img src={selectedImage} alt="Preview" className="preview-image" />
                            ) : (
                                <>
                                    <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📁</div>
                                    <p style={{ fontSize: '1.2rem', fontWeight: 600 }}>Click to Upload</p>
                                    <p style={{ fontSize: '0.9rem', opacity: 0.7 }}>JPG, PNG supported</p>
                                </>
                            )}
                        </label>
                    </div>
                </div>

                {/* RIGHT PANEL: INTERFACE */}
                <div className="ips-right-panel">

                    {isGenerating ? (
                        <div className="loading-overlay">
                            <div className="magic-spinner"></div>
                            <p>✨ Creating Masterpiece...</p>
                            <span style={{ fontSize: '0.8rem', color: '#888' }}>This runs locally on your CPU</span>
                        </div>
                    ) : resultImage ? (
                        <div className="result-display">
                            <div className="ips-title">🎉 Result</div>
                            <div className="result-image-container">
                                <img src={resultImage} alt="Generated Art" className="final-result-img" />
                            </div>
                            <div className="result-buttons">
                                <button className="secondary-btn" onClick={() => setResultImage(null)}>
                                    Reset
                                </button>
                                <button className="primary-btn" onClick={handleDownload}>
                                    Download
                                </button>
                            </div>
                        </div>
                    ) : (
                        <>
                            <div>
                                <div className="ips-title">2. Choose Style</div>
                                <div className="style-grid">
                                    {['Anime', 'Cyberpunk', 'Neon Lights', 'Watercolor', 'Sketch', 'Vintage', 'Oil Painting', 'Pixel Art', 'Remove Background'].map(style => (
                                        <button
                                            key={style}
                                            className={`style-btn ${stylePrompt === style ? 'active' : ''}`}
                                            onClick={() => setStylePrompt(style)}
                                        >
                                            {style}
                                        </button>
                                    ))}
                                </div>
                            </div>

                            <div>
                                <div className="ips-title">3. Refine (Optional)</div>
                                <textarea
                                    className="prompt-textarea"
                                    placeholder="Add custom details (e.g., 'blue eyes, sunset background')..."
                                    value={stylePrompt === 'Remove Background' ? 'Removing background...' : stylePrompt}
                                    onChange={(e) => setStylePrompt(e.target.value)}
                                    disabled={stylePrompt === 'Remove Background'}
                                ></textarea>
                            </div>

                            <div className="strength-control">
                                <div className="slider-header">
                                    <span>Style Strength</span>
                                    <span>{Math.round(styleStrength * 100)}%</span>
                                </div>
                                <input
                                    type="range"
                                    min="0.1"
                                    max="1.0"
                                    step="0.05"
                                    value={styleStrength}
                                    onChange={(e) => setStyleStrength(parseFloat(e.target.value))}
                                    className="slider-input"
                                />
                            </div>

                            <button
                                className="generate-action-btn"
                                onClick={handleGenerate}
                                disabled={!selectedImage || !stylePrompt}
                            >
                                ✨ Generate Art
                            </button>
                        </>
                    )}
                </div>

            </div>
        </div>
    );
};

export default ImagePlusStyle;
