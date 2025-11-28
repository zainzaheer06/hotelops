import React, { useEffect, useState } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import { Provider, useSelector, useDispatch } from 'react-redux';
import { store, addNotification } from './src/store/store';
import Toast from 'react-native-toast-message';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { I18nManager, View, ActivityIndicator, Alert, Platform, TouchableOpacity, Text } from 'react-native';
import { useTranslation } from 'react-i18next';
import { Ionicons } from '@expo/vector-icons';
import { socketService } from './src/services/socketService';
import { notificationService } from './src/services/notificationService';

// Import i18n
import i18n from './src/i18n';

// Import screens
import LanguageSelectionScreen from './src/screens/LanguageSelectionScreen';
import LoginScreen from './src/screens/LoginScreen';
import HomeScreen from './src/screens/HomeScreen';
import ServicesScreen from './src/screens/ServicesScreen';
import ServiceTemplateScreen from './src/screens/ServiceTemplateScreen';
import CreateRequestScreen from './src/screens/CreateRequestScreen';
import RequestsScreen from './src/screens/RequestsScreen';
import ProfileScreen from './src/screens/ProfileScreen';
import NotificationsScreen from './src/screens/NotificationsScreen';

const Stack = createStackNavigator();

function AppNavigator() {
  const { t } = useTranslation();
  const dispatch = useDispatch();
  const { user } = useSelector((state) => state.auth);
  const { unreadCount } = useSelector((state) => state.notifications);

  useEffect(() => {
    // Initialize notification service
    notificationService.initialize();

    return () => {
      notificationService.cleanup();
    };
  }, []);

  useEffect(() => {
    // Connect socket when user is logged in
    if (user?.id) {
      socketService.connect(user.id);

      const handleStatusChange = (data) => {
        console.log('✅ Guest App: handleStatusChange called with:', data);
        
        // Get status-specific emoji for toast only
        const statusEmoji = {
          'acknowledged': '✅',
          'in_progress': '�',
          'completed': '✓',
          'assigned': '👤',
        };
        
        const emoji = statusEmoji[data.status] || '📢';
        const toastTitle = `${emoji} ${data.title || 'Request Status Update'}`;
        const title = data.title || 'Request Status Update'; // No emoji for device notification
        const message = data.message || `Status: ${data.status}`;
        
        console.log('✅ Showing notification:', { title, message, status: data.status });
        
        // Add to Redux store
        dispatch(addNotification({
          id: Date.now(),
          title,
          message,
          type: 'status',
          status: data.status,
          timestamp: new Date().toISOString(),
          read: false,
          data: data,
        }));
        
        // Show toast notification
        Toast.show({
          type: data.status === 'completed' ? 'success' : 'info',
          text1: toastTitle,
          text2: message,
          visibilityTime: 5000,
          position: 'top',
        });
        
        // Show device notification without emoji
        notificationService.showNotification(title, message, data);
        
        console.log('✅ Notification shown successfully');
      };

      // Only listen to request_status_changed to avoid duplicates
      // Backend emits both 'request_status_changed' and 'new_notification' for the same event
      socketService.on('request_status_changed', handleStatusChange);

      return () => {
        socketService.off('request_status_changed', handleStatusChange);
      };
    }
  }, [user]);

  const NotificationButton = ({ navigation }) => (
    <TouchableOpacity
      style={{ marginRight: I18nManager.isRTL ? 0 : 15, marginLeft: I18nManager.isRTL ? 15 : 0 }}
      onPress={() => {
        navigation.navigate('Notifications');
      }}
    >
      <View>
        <Ionicons name="notifications-outline" size={24} color="#fff" />
        {unreadCount > 0 && (
          <View style={{
            position: 'absolute',
            right: -6,
            top: -3,
            backgroundColor: '#ef4444',
            borderRadius: 10,
            minWidth: 18,
            height: 18,
            justifyContent: 'center',
            alignItems: 'center',
            paddingHorizontal: 4,
          }}>
            <Text style={{ color: '#fff', fontSize: 10, fontWeight: 'bold' }}>
              {unreadCount > 9 ? '9+' : unreadCount}
            </Text>
          </View>
        )}
      </View>
    </TouchableOpacity>
  );
  
  return (
    <Stack.Navigator 
      screenOptions={({ navigation }) => ({
        headerStyle: {
          backgroundColor: '#2563eb',
        },
        headerTintColor: '#fff',
        headerTitleStyle: {
          fontWeight: 'bold',
        },
        headerTitleAlign: 'center',
        headerBackTitleVisible: false,
        headerRight: () => <NotificationButton navigation={navigation} />,
      })}
    >
      <Stack.Screen 
        name="LanguageSelection" 
        component={LanguageSelectionScreen} 
        options={{ 
          headerShown: true,
          title: t('languageSelection.title'),
          headerRight: null,
        }}
      />
      <Stack.Screen 
        name="Login" 
        component={LoginScreen} 
        options={{ headerShown: false }}
      />
      <Stack.Screen 
        name="Home" 
        component={HomeScreen}
        options={{ 
          title: t('home.welcome'),
          headerLeft: null,
        }}
      />
      <Stack.Screen 
        name="Services" 
        component={ServicesScreen}
        options={{ title: t('services.title') }}
      />
      <Stack.Screen 
        name="ServiceTemplate" 
        component={ServiceTemplateScreen}
        options={{ title: t('serviceTemplate.selectItems') }}
      />
      <Stack.Screen 
        name="CreateRequest" 
        component={CreateRequestScreen}
        options={{ title: t('createRequest.title') }}
      />
      <Stack.Screen 
        name="Requests" 
        component={RequestsScreen}
        options={{ title: t('requests.title') }}
      />
      <Stack.Screen 
        name="Profile" 
        component={ProfileScreen}
        options={{ title: t('settings.title') }}
      />
      <Stack.Screen 
        name="Notifications" 
        component={NotificationsScreen}
        options={{ 
          title: t('settings.notifications'),
          headerRight: null,
        }}
      />
    </Stack.Navigator>
  );
}

export default function App() {
  const [initialRoute, setInitialRoute] = useState(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    checkLanguageSelection();
  }, []);

  const checkLanguageSelection = async () => {
    try {
      const savedLanguage = await AsyncStorage.getItem('@guest_app_language');
      
      // If language is already selected, go to Login, otherwise show Language Selection
      if (savedLanguage) {
        // Change i18n language
        await i18n.changeLanguage(savedLanguage);
        
        // Set RTL if Arabic
        const isRTL = savedLanguage === 'ar';
        const needsRTLChange = I18nManager.isRTL !== isRTL;
        
        if (needsRTLChange) {
          I18nManager.forceRTL(isRTL);
          I18nManager.allowRTL(isRTL);
          
          // On native platforms, we need to reload for RTL to take effect
          if (Platform.OS !== 'web') {
            Alert.alert(
              'Language Changed',
              'Please restart the app for the layout to update properly.',
              [{ text: 'OK' }]
            );
          }
        }
        
        setInitialRoute('Login');
      } else {
        setInitialRoute('LanguageSelection');
      }
    } catch (error) {
      console.error('Error checking language:', error);
      setInitialRoute('LanguageSelection');
    } finally {
      setIsReady(true);
    }
  };

  if (!isReady || !initialRoute) {
    return (
      <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: '#2563eb' }}>
        <ActivityIndicator size="large" color="#ffffff" />
      </View>
    );
  }

  return (
    <Provider store={store}>
      <NavigationContainer>
        <AppNavigator />
        <Toast />
      </NavigationContainer>
    </Provider>
  );
}