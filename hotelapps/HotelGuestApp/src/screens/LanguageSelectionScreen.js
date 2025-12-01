import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  SafeAreaView,
  StatusBar,
  I18nManager,
  Alert,
  Animated,
  Platform,
} from 'react-native';
import { useTranslation } from 'react-i18next';
import { LinearGradient } from 'expo-linear-gradient';
import { Ionicons } from '@expo/vector-icons';
import { LANGUAGES, changeLanguage } from '../i18n';

export default function LanguageSelectionScreen({ navigation, route }) {
  const { t, i18n } = useTranslation();
  const [selectedLanguage, setSelectedLanguage] = useState(i18n.language);
  const [isChanging, setIsChanging] = useState(false);
  
  const fromSettings = route?.params?.fromSettings || false;

  const handleLanguageSelect = async (languageCode) => {
    if (isChanging) return;
    
    setSelectedLanguage(languageCode);
    setIsChanging(true);

    try {
      const success = await changeLanguage(languageCode);
      
      if (success) {
        // Check if RTL changed
        const isRTL = languageCode === 'ar';
        const needsReload = I18nManager.isRTL !== isRTL;
        
        if (needsReload && Platform.OS !== 'web') {
          // Show alert that app needs manual reload for RTL
          Alert.alert(
            'Language Changed',
            'Please close and reopen the app to apply the new layout direction.',
            [
              {
                text: 'OK',
                onPress: () => {
                  if (fromSettings) {
                    navigation.goBack();
                  } else {
                    navigation.replace('Login');
                  }
                },
              },
            ]
          );
        } else {
          // Navigate without reload
          setTimeout(() => {
            if (fromSettings) {
              navigation.goBack();
            } else {
              navigation.replace('Login');
            }
          }, 300);
        }
      }
    } catch (error) {
      console.error('Error changing language:', error);
      Alert.alert(t('common.error'), 'Failed to change language');
    } finally {
      setIsChanging(false);
    }
  };

  return (
    <View style={styles.container}>
      <StatusBar barStyle="light-content" />
      <LinearGradient
        colors={['#2563eb', '#1e40af', '#1e3a8a']}
        style={styles.gradient}
      >
        <SafeAreaView style={styles.safeArea}>
        <View style={styles.header}>
          <Ionicons name="language" size={36} color="#ffffff" style={styles.headerIcon} />
          <Text style={styles.title}>{t('languageSelection.title')}</Text>
          <Text style={styles.subtitle}>{t('languageSelection.subtitle')}</Text>
        </View>

        <ScrollView
          style={styles.scrollView}
          contentContainerStyle={styles.languageList}
          showsVerticalScrollIndicator={false}
        >
          {LANGUAGES.map((language) => {
            const isSelected = selectedLanguage === language.code;
            
            return (
              <TouchableOpacity
                key={language.code}
                style={[
                  styles.languageCard,
                  isSelected && styles.languageCardSelected,
                ]}
                onPress={() => handleLanguageSelect(language.code)}
                disabled={isChanging}
                activeOpacity={0.7}
              >
                <View style={styles.languageContent}>
                  <View style={[styles.flagContainer, isSelected && styles.flagContainerSelected]}>
                    <Text style={styles.flag}>{language.flag}</Text>
                  </View>
                  <View style={styles.languageText}>
                    <Text style={[
                      styles.languageName,
                      isSelected && styles.languageNameSelected
                    ]}>
                      {language.nativeName}
                    </Text>
                    <Text style={[
                      styles.languageEnglishName,
                      isSelected && styles.languageEnglishNameSelected
                    ]}>
                      {language.name}
                    </Text>
                  </View>
                </View>
                
                {isSelected && (
                  <View style={styles.checkmark}>
                    <Ionicons name="checkmark-circle" size={32} color="#10b981" />
                  </View>
                )}
              </TouchableOpacity>
            );
          })}

          {!fromSettings && (
            <Text style={[styles.footerNote, I18nManager.isRTL && styles.textRTL]}>
              {t('languageSelection.footerText')}
            </Text>
          )}
        </ScrollView>
        </SafeAreaView>
      </LinearGradient>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#1e3a8a',
  },
  gradient: {
    flex: 1,
  },
  safeArea: {
    flex: 1,
  },
  header: {
    paddingTop: 30,
    paddingHorizontal: 24,
    paddingBottom: 20,
    alignItems: 'center',
  },
  headerIcon: {
    marginBottom: 12,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#ffffff',
    marginBottom: 6,
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 15,
    color: '#e0e7ff',
    textAlign: 'center',
    lineHeight: 22,
  },
  scrollView: {
    flex: 1,
  },
  languageList: {
    paddingHorizontal: 20,
    paddingBottom: 30,
  },
  languageCard: {
    backgroundColor: 'rgba(255, 255, 255, 0.95)',
    borderRadius: 16,
    padding: 14,
    marginBottom: 10,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
    borderWidth: 2,
    borderColor: 'transparent',
  },
  languageCardSelected: {
    backgroundColor: '#ffffff',
    borderWidth: 2,
    borderColor: '#10b981',
    shadowOpacity: 0.15,
    elevation: 5,
  },
  languageContent: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  flagContainer: {
    width: 50,
    height: 50,
    borderRadius: 25,
    backgroundColor: '#f3f4f6',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 12,
    borderWidth: 2,
    borderColor: '#e5e7eb',
  },
  flagContainerSelected: {
    backgroundColor: '#f0fdf4',
    borderColor: '#86efac',
  },
  flag: {
    fontSize: 28,
  },
  languageText: {
    flex: 1,
  },
  languageName: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 2,
  },
  languageNameSelected: {
    color: '#059669',
    fontWeight: 'bold',
  },
  languageEnglishName: {
    fontSize: 13,
    color: '#6b7280',
    fontWeight: '500',
  },
  languageEnglishNameSelected: {
    color: '#10b981',
  },
  checkmark: {
    marginLeft: 12,
  },
  footerNote: {
    fontSize: 13,
    color: 'rgba(255, 255, 255, 0.85)',
    textAlign: 'center',
    lineHeight: 20,
    marginTop: 20,
    marginBottom: 10,
    paddingHorizontal: 10,
  },
  textRTL: {
    textAlign: 'right',
    writingDirection: 'rtl',
  },
});
