import React, { useEffect } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import { Provider } from 'react-redux';
import { store } from './src/store/store';
import Toast from 'react-native-toast-message';

// Import screens
import LoginScreen from './src/screens/LoginScreen';
import HomeScreen from './src/screens/HomeScreen';
import ServicesScreen from './src/screens/ServicesScreen';
import ServiceTemplateScreen from './src/screens/ServiceTemplateScreen';
import CreateRequestScreen from './src/screens/CreateRequestScreen';
import RequestsScreen from './src/screens/RequestsScreen';


const Stack = createStackNavigator();

export default function App() {
  return (
    <Provider store={store}>
      <NavigationContainer>
        <Stack.Navigator 
          initialRouteName="Login"
          screenOptions={{
            headerStyle: {
              backgroundColor: '#2563eb',
            },
            headerTintColor: '#fff',
            headerTitleStyle: {
              fontWeight: 'bold',
            },
          }}
        >
          <Stack.Screen 
            name="Login" 
            component={LoginScreen} 
            options={{ headerShown: false }}
          />
          <Stack.Screen 
            name="Home" 
            component={HomeScreen}
            options={{ title: 'Hotel Services' }}
          />
          <Stack.Screen 
            name="Services" 
            component={ServicesScreen}
            options={{ title: 'Available Services' }}
          />
          <Stack.Screen 
            name="ServiceTemplate" 
            component={ServiceTemplateScreen}
            options={{ title: 'Select Items' }}
          />
          <Stack.Screen 
            name="CreateRequest" 
            component={CreateRequestScreen}
            options={{ title: 'New Service Request' }}
          />
          <Stack.Screen 
            name="Requests" 
            component={RequestsScreen}
            options={{ title: 'My Requests' }}
          />
        </Stack.Navigator>
        <Toast />
      </NavigationContainer>
    </Provider>
  );
}