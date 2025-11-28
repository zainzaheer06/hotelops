import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
  I18nManager,
} from 'react-native';
import { useDispatch } from 'react-redux';
import { useTranslation } from 'react-i18next';
import { apiService } from '../services/api';
import { addRequest } from '../store/store';
import Toast from 'react-native-toast-message';
import { REQUEST_TYPES } from '../utils/config';

export default function CreateRequestScreen({ route, navigation }) {
  const { serviceType, prefilledTitle, prefilledDescription, prefilledNotes } = route.params;
  const dispatch = useDispatch();
  const { t } = useTranslation();
  
  const [title, setTitle] = useState(prefilledTitle || '');
  const [description, setDescription] = useState(prefilledDescription || '');
  const [specialInstructions, setSpecialInstructions] = useState(prefilledNotes || '');
  const [loading, setLoading] = useState(false);

  const serviceInfo = REQUEST_TYPES[serviceType] || { name: 'Service Request' };

  const handleSubmit = async () => {
    if (!title.trim() || !description.trim()) {
      Toast.show({
        type: 'error',
        text1: t('common.error'),
        text2: t('createRequest.error'),
      });
      return;
    }

    setLoading(true);
    
    try {
      const requestData = {
        type: serviceType,
        title: title.trim(),
        description: description.trim(),
        special_instructions: specialInstructions.trim() || null,
      };

      const response = await apiService.createRequest(requestData);
      dispatch(addRequest(response));
      
      Toast.show({
        type: 'success',
        text1: t('common.success'),
        text2: t('createRequest.success'),
      });
      
      navigation.goBack();
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: t('common.error'),
        text2: error.message,
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView 
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView style={styles.scrollView}>
        <View style={[styles.header, I18nManager.isRTL && styles.headerRTL]}>
          <Text style={[styles.title, I18nManager.isRTL && styles.textRTL]}>
            {serviceInfo.name}
          </Text>
          <Text style={[styles.subtitle, I18nManager.isRTL && styles.textRTL]}>
            {t('createRequest.title')}
          </Text>
        </View>

        <View style={styles.form}>
          <Text style={[styles.label, I18nManager.isRTL && styles.textRTL]}>
            {t('createRequest.requestTitle')} *
          </Text>
          <TextInput
            style={[styles.input, I18nManager.isRTL && styles.inputRTL]}
            value={title}
            onChangeText={setTitle}
            placeholder={t('createRequest.titlePlaceholder')}
            maxLength={100}
            textAlign={I18nManager.isRTL ? 'right' : 'left'}
          />

          <Text style={[styles.label, I18nManager.isRTL && styles.textRTL]}>
            {t('createRequest.description')} *
          </Text>
          <TextInput
            style={[styles.input, styles.textArea, I18nManager.isRTL && styles.inputRTL]}
            value={description}
            onChangeText={setDescription}
            placeholder={t('createRequest.descriptionPlaceholder')}
            multiline
            numberOfLines={4}
            textAlignVertical="top"
            maxLength={500}
            textAlign={I18nManager.isRTL ? 'right' : 'left'}
          />

          <Text style={[styles.label, I18nManager.isRTL && styles.textRTL]}>
            {t('createRequest.specialInstructions')}
          </Text>
          <TextInput
            style={[styles.input, styles.textArea, I18nManager.isRTL && styles.inputRTL]}
            value={specialInstructions}
            onChangeText={setSpecialInstructions}
            placeholder={t('createRequest.instructionsPlaceholder')}
            multiline
            numberOfLines={3}
            textAlignVertical="top"
            maxLength={300}
            textAlign={I18nManager.isRTL ? 'right' : 'left'}
          />

          <TouchableOpacity
            style={[styles.submitButton, loading && styles.disabledButton]}
            onPress={handleSubmit}
            disabled={loading}
          >
            <Text style={styles.submitButtonText}>
              {loading ? t('createRequest.submitting') : t('createRequest.submitRequest')}
            </Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  scrollView: {
    flex: 1,
  },
  header: {
    padding: 20,
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  headerRTL: {
    alignItems: 'flex-end',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  subtitle: {
    fontSize: 16,
    color: '#64748b',
    marginTop: 5,
  },
  textRTL: {
    textAlign: 'right',
    writingDirection: 'rtl',
  },
  form: {
    padding: 20,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 8,
    marginTop: 15,
  },
  input: {
    borderWidth: 1,
    borderColor: '#d1d5db',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    backgroundColor: 'white',
  },
  inputRTL: {
    textAlign: 'right',
  },
  textArea: {
    height: 100,
  },
  submitButton: {
    backgroundColor: '#2563eb',
    padding: 16,
    borderRadius: 8,
    alignItems: 'center',
    marginTop: 30,
  },
  disabledButton: {
    backgroundColor: '#94a3b8',
  },
  submitButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
