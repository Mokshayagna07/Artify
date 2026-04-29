import React, { createContext, useContext, useState } from 'react';
import marqueeImage from '../assets/hero_marquee.png';

const GalleryContext = createContext();

export const useGallery = () => {
    const context = useContext(GalleryContext);
    if (!context) {
        throw new Error('useGallery must be used within a GalleryProvider');
    }
    return context;
};

export const GalleryProvider = ({ children }) => {
    // Mock Data with Timestamps
    const now = Date.now();
    const initialImages = [
        { id: '1001', src: marqueeImage, timestamp: now - 1000 * 60 * 5, label: 'Cyberpunk City' },
        { id: '1002', src: marqueeImage, timestamp: now - 1000 * 60 * 30, label: 'Neon Samurai' },
        { id: '1003', src: marqueeImage, timestamp: now - 1000 * 60 * 60 * 5, label: 'Space Station' },
        { id: '1004', src: marqueeImage, timestamp: now - 1000 * 60 * 60 * 25, label: 'Ancient Ruins' },
        { id: '1005', src: marqueeImage, timestamp: now - 1000 * 60 * 60 * 24 * 5, label: 'Forest Spirit' },
        { id: '1006', src: marqueeImage, timestamp: now - 1000 * 60 * 60 * 24 * 40, label: 'Ocean Depth' },
        { id: '1007', src: marqueeImage, timestamp: now - 1000 * 60 * 60 * 24 * 400, label: 'Galaxy Whirl' },
    ];

    const [galleryImages, setGalleryImages] = useState(() => {
        const saved = localStorage.getItem('galleryImages');
        return saved ? JSON.parse(saved) : initialImages;
    });

    React.useEffect(() => {
        try {
            localStorage.setItem('galleryImages', JSON.stringify(galleryImages));
        } catch (error) {
            console.error("Failed to save gallery to localStorage (likely quota exceeded):", error);
            // Optional: You could implement logic here to remove old images or alert the user
        }
    }, [galleryImages]);

    const addImageToGallery = (imageData) => {
        const newImage = {
            id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`, // Unique String ID
            src: imageData.src,
            timestamp: Date.now(),
            label: imageData.label || 'Generated Image',
            prompt: imageData.prompt || '',
            style: imageData.style || 'Default'
        };

        setGalleryImages(prev => [newImage, ...prev]); // Add to beginning
    };

    const deleteImageFromGallery = (imageId) => {
        setGalleryImages(prev => prev.filter(img => String(img.id) !== String(imageId)));
    };

    const toggleFavorite = (imageId) => {
        setGalleryImages(prev => prev.map(img =>
            String(img.id) === String(imageId)
                ? { ...img, isFavorite: !img.isFavorite }
                : img
        ));
    };

    const value = {
        galleryImages,
        addImageToGallery,
        deleteImageFromGallery,
        toggleFavorite
    };

    return (
        <GalleryContext.Provider value={value}>
            {children}
        </GalleryContext.Provider>
    );
};
