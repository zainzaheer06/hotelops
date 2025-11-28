import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert,
  KeyboardAvoidingView,
  Platform,
  I18nManager,
} from 'react-native';
import { useDispatch } from 'react-redux';
import { useTranslation } from 'react-i18next';
import { apiService } from '../services/api';
import { loginStart, loginSuccess, loginError } from '../store/store';
import Toast from 'react-native-toast-message';
import { LANGUAGES } from '../i18n';

export default function LoginScreen({ navigation }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const dispatch = useDispatch();
  const { t, i18n } = useTranslation();

  // Get current language info
  const currentLang = LANGUAGES.find(lang => lang.code === i18n.language) || LANGUAGES[0];

  const handleLogin = async () => {
    if (!email || !password) {
      Toast.show({
        type: 'error',
        text1: t('common.error'),
        text2: t('login.errors.invalidEmail'),
      });
      return;
    }

    dispatch(loginStart());
    
    try {
      const data = await apiService.login(email, password);
      dispatch(loginSuccess(data.user));
      
      Toast.show({
        type: 'success',
        text1: t('common.success'),
        text2: t('common.success'),
      });
      
      navigation.replace('Home');
    } catch (error) {
      dispatch(loginError(error.message));
      Toast.show({
        type: 'error',
        text1: t('common.error'),
        text2: t('login.errors.invalidCredentials'),
      });
    }
  };

  const handleChangeLanguage = () => {
    navigation.navigate('LanguageSelection', { fromSettings: false });
  };

  return (
    <KeyboardAvoidingView 
      style={styles.container} 
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      {/* Language Selector Button */}
      <TouchableOpacity 
        style={styles.languageButton}
        onPress={handleChangeLanguage}
      >
        <Text style={styles.languageFlag}>{currentLang.flag}</Text>
        <Text style={styles.languageText}>{currentLang.nativeName}</Text>
      </TouchableOpacity>

      <View style={styles.form}>
        <Text style={styles.title}>{t('login.title')}</Text>
        <Text style={styles.subtitle}>{t('login.subtitle')}</Text>
        
        <TextInput
          style={[styles.input, I18nManager.isRTL && styles.inputRTL]}
          placeholder={t('login.emailPlaceholder')}
          value={email}
          onChangeText={setEmail}
          keyboardType="email-address"
          autoCapitalize="none"
          textAlign={I18nManager.isRTL ? 'right' : 'left'}
        />
        
        <TextInput
          style={[styles.input, I18nManager.isRTL && styles.inputRTL]}
          placeholder={t('login.passwordPlaceholder')}
          value={password}
          onChangeText={setPassword}
          secureTextEntry
          textAlign={I18nManager.isRTL ? 'right' : 'left'}
        />
        
        <TouchableOpacity style={styles.button} onPress={handleLogin}>
          <Text style={styles.buttonText}>{t('login.signIn')}</Text>
        </TouchableOpacity>
        
        <View style={styles.guestInfoBox}>
          <Text style={styles.guestInfoTitle}>🏨 Guest Login</Text>
          <Text style={styles.guestInfoText}>
            Use your email address for both username and password.{'\n'}
            Your account is activated when you check in at the front desk.
          </Text>
        </View>
        
        <Text style={styles.demoText}>
          Demo: guest1@example.com / guest123
        </Text>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
    justifyContent: 'center',
  },
  languageButton: {
    position: 'absolute',
    top: 50,
    right: 20,
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'white',
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 25,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
    zIndex: 10,
  },
  languageFlag: {
    fontSize: 24,
    marginRight: 8,
  },
  languageText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1e293b',
  },
  form: {
    padding: 20,
    margin: 20,
    backgroundColor: 'white',
    borderRadius: 10,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 10,
    color: '#1e293b',
  },
  subtitle: {
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 30,
    color: '#64748b',
  },
  input: {
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: 8,
    padding: 15,
    marginBottom: 15,
    fontSize: 16,
  },
  inputRTL: {
    textAlign: 'right',
  },
  button: {
    backgroundColor: '#2563eb',
    padding: 15,
    borderRadius: 8,
    alignItems: 'center',
    marginTop: 10,
  },
  buttonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
  guestInfoBox: {
    backgroundColor: '#eff6ff',
    padding: 16,
    borderRadius: 12,
    marginTop: 20,
    borderWidth: 1,
    borderColor: '#bfdbfe',
  },
  guestInfoTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e40af',
    marginBottom: 8,
    textAlign: 'center',
  },
  guestInfoText: {
    fontSize: 13,
    color: '#1e40af',
    textAlign: 'center',
    lineHeight: 20,
  },
  demoText: {
    textAlign: 'center',
    marginTop: 20,
    color: '#64748b',
    fontSize: 14,
  },
});