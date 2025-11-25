// Test file to verify icon names work with Ionicons
import { Ionicons } from '@expo/vector-icons';

// List of all icons used in the app
export const USED_ICONS = {
  // HomeScreen icons
  'add-circle': 'add-circle',
  'list': 'list',
  'information-circle': 'information-circle',
  'person': 'person',
  'chevron-forward': 'chevron-forward',
  
  // Service type icons from config
  'restaurant-outline': 'restaurant-outline',
  'home-outline': 'home-outline', 
  'construct-outline': 'construct-outline',
  'call-outline': 'call-outline',
  'restaurant': 'restaurant',
  'flower-outline': 'flower-outline',
  'car-outline': 'car-outline',
  
  // CreateRequestScreen icons
  'arrow-back': 'arrow-back',
  'alert-circle': 'alert-circle',
  'paper-plane': 'paper-plane',
  
  // RequestsScreen icons
  'star': 'star',
  'clipboard': 'clipboard',
  'time': 'time',
  'checkmark-circle': 'checkmark-circle',
};

// Alternative icons if some don't work
export const ICON_FALLBACKS = {
  'home-outline': 'home',
  'construct-outline': 'construct', 
  'call-outline': 'call',
  'flower-outline': 'flower',
  'car-outline': 'car',
  'restaurant-outline': 'restaurant',
};
