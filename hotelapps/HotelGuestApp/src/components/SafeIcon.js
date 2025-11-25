import React from 'react';
import { Ionicons } from '@expo/vector-icons';

// Safe icon component that provides fallbacks
export const SafeIcon = ({ name, size = 24, color = '#000', fallback = 'help-circle' }) => {
  try {
    return <Ionicons name={name} size={size} color={color} />;
  } catch (error) {
    console.warn(`Icon "${name}" not found, using fallback "${fallback}"`);
    return <Ionicons name={fallback} size={size} color={color} />;
  }
};

// Common icon names that are guaranteed to work in Ionicons
export const SAFE_ICONS = {
  home: 'home',
  add: 'add',
  list: 'list',
  person: 'person',
  restaurant: 'restaurant',
  build: 'build',
  car: 'car',
  call: 'call',
  information: 'information-circle',
  chevron: 'chevron-forward',
  back: 'arrow-back',
  send: 'send',
  star: 'star',
  clipboard: 'clipboard',
  time: 'time',
  checkmark: 'checkmark-circle',
  bed: 'bed',
  leaf: 'leaf',
  'fast-food': 'fast-food',
  'help-circle': 'help-circle',
};

export default SafeIcon;
