import React from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  SafeAreaView,
  I18nManager,
  Alert,
} from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { useTranslation } from 'react-i18next';
import { Ionicons } from '@expo/vector-icons';
import { logout } from '../store/store';
import { LANGUAGES, getCurrentLanguage } from '../i18n';

export default function ProfileScreen({ navigation }) {
  const { user } = useSelector((state) => state.auth);
  const dispatch = useDispatch();
  const { t } = useTranslation();

  const currentLanguageCode = getCurrentLanguage();
  const currentLanguage = LANGUAGES.find(lang => lang.code === currentLanguageCode) || LANGUAGES[0];

  const handleLogout = () => {
    Alert.alert(
      t('settings.logout'),
      t('settings.logoutConfirm'),
      [
        {
          text: t('settings.cancel'),
          style: 'cancel',
        },
        {
          text: t('settings.confirm'),
          style: 'destructive',
          onPress: () => {
            dispatch(logout());
            navigation.replace('Login');
          },
        },
      ]
    );
  };

  const handleChangeLanguage = () => {
    navigation.navigate('LanguageSelection', { fromSettings: true });
  };

  const profileSections = [
    {
      title: t('settings.profile'),
      items: [
        {
          icon: 'person-outline',
          label: t('login.email'),
          value: user?.email || 'N/A',
          color: '#2563eb',
        },
        {
          icon: 'call-outline',
          label: t('settings.profile'),
          value: user?.first_name ? `${user.first_name} ${user.last_name || ''}`.trim() : 'Guest',
          color: '#10b981',
        },
        {
          icon: 'bed-outline',
          label: t('home.roomNumber', { number: '' }).replace(/\s+/g, ' ').trim(),
          value: user?.guest_profile?.room?.number ? `Room ${user.guest_profile.room.number}` : (user?.guest_profile?.room_id ? `Room ${user.guest_profile.room_id}` : 'Not assigned'),
          color: '#f59e0b',
        },
      ],
    },
    {
      title: t('settings.title'),
      items: [
        {
          icon: 'language-outline',
          label: t('settings.language'),
          value: currentLanguage.nativeName,
          color: '#8b5cf6',
          onPress: handleChangeLanguage,
          showChevron: true,
        },
        {
          icon: 'notifications-outline',
          label: t('settings.notifications'),
          value: t('common.ok'),
          color: '#ec4899',
          onPress: () => Alert.alert(t('common.loading'), 'Notification settings coming soon!'),
          showChevron: true,
        },
      ],
    },
    {
      title: t('settings.about'),
      items: [
        {
          icon: 'information-circle-outline',
          label: t('settings.about'),
          value: 'Version 1.0.0',
          color: '#14b8a6',
          onPress: () => Alert.alert('Hotel Guest App', 'Version 1.0.0\n\nA modern hotel service request application.'),
          showChevron: true,
        },
      ],
    },
  ];

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView>
        {/* Profile Header */}
        <View style={[styles.profileHeader, I18nManager.isRTL && styles.profileHeaderRTL]}>
          <View style={styles.avatarContainer}>
            <Ionicons name="person" size={40} color="#fff" />
          </View>
          <View style={[styles.profileInfo, I18nManager.isRTL && styles.profileInfoRTL]}>
            <Text style={[styles.profileName, I18nManager.isRTL && styles.textRTL]}>
              {user?.first_name ? `${user.first_name} ${user.last_name || ''}`.trim() : 'Guest User'}
            </Text>
            <Text style={[styles.profileEmail, I18nManager.isRTL && styles.textRTL]}>
              {user?.email || 'guest@hotel.com'}
            </Text>
          </View>
        </View>

        {/* Profile Sections */}
        {profileSections.map((section, sectionIndex) => (
          <View key={sectionIndex} style={styles.section}>
            <Text style={[styles.sectionTitle, I18nManager.isRTL && styles.textRTL]}>
              {section.title}
            </Text>
            {section.items.map((item, itemIndex) => (
              <TouchableOpacity
                key={itemIndex}
                style={[styles.settingItem, I18nManager.isRTL && styles.settingItemRTL]}
                onPress={item.onPress}
                disabled={!item.onPress}
                activeOpacity={item.onPress ? 0.7 : 1}
              >
                <View style={[styles.settingLeft, I18nManager.isRTL && styles.settingLeftRTL]}>
                  <View style={[styles.settingIcon, { backgroundColor: item.color + '15' }]}>
                    <Ionicons name={item.icon} size={22} color={item.color} />
                  </View>
                  <View style={styles.settingText}>
                    <Text style={[styles.settingLabel, I18nManager.isRTL && styles.textRTL]}>
                      {item.label}
                    </Text>
                    <Text style={[styles.settingValue, I18nManager.isRTL && styles.textRTL]} numberOfLines={1}>
                      {item.value}
                    </Text>
                  </View>
                </View>
                {item.showChevron && (
                  <Ionicons 
                    name={I18nManager.isRTL ? "chevron-back" : "chevron-forward"} 
                    size={20} 
                    color="#94a3b8" 
                  />
                )}
              </TouchableOpacity>
            ))}
          </View>
        ))}

        {/* Logout Button */}
        <TouchableOpacity style={styles.logoutButton} onPress={handleLogout}>
          <Ionicons name="log-out-outline" size={22} color="#ef4444" />
          <Text style={styles.logoutText}>{t('settings.logout')}</Text>
        </TouchableOpacity>

        {/* Footer */}
        <View style={styles.footer}>
          <Text style={[styles.footerText, I18nManager.isRTL && styles.textRTL]}>
            Hotel Guest App
          </Text>
          <Text style={[styles.footerSubtext, I18nManager.isRTL && styles.textRTL]}>
            © 2024 All rights reserved
          </Text>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  profileHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 20,
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  profileHeaderRTL: {
    flexDirection: 'row-reverse',
  },
  avatarContainer: {
    width: 70,
    height: 70,
    borderRadius: 35,
    backgroundColor: '#2563eb',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: I18nManager.isRTL ? 0 : 15,
    marginLeft: I18nManager.isRTL ? 15 : 0,
  },
  profileInfo: {
    flex: 1,
  },
  profileInfoRTL: {
    alignItems: 'flex-end',
  },
  profileName: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 4,
  },
  profileEmail: {
    fontSize: 14,
    color: '#64748b',
  },
  textRTL: {
    textAlign: 'right',
    writingDirection: 'rtl',
  },
  section: {
    marginTop: 20,
    backgroundColor: 'white',
    paddingVertical: 10,
  },
  sectionTitle: {
    fontSize: 13,
    fontWeight: '600',
    color: '#64748b',
    textTransform: 'uppercase',
    paddingHorizontal: 20,
    paddingVertical: 10,
    letterSpacing: 0.5,
  },
  settingItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 20,
    paddingVertical: 15,
    borderBottomWidth: 1,
    borderBottomColor: '#f1f5f9',
  },
  settingItemRTL: {
    flexDirection: 'row-reverse',
  },
  settingLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  settingLeftRTL: {
    flexDirection: 'row-reverse',
  },
  settingIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: I18nManager.isRTL ? 0 : 12,
    marginLeft: I18nManager.isRTL ? 12 : 0,
  },
  settingText: {
    flex: 1,
  },
  settingLabel: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 2,
  },
  settingValue: {
    fontSize: 14,
    color: '#64748b',
  },
  logoutButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'white',
    marginHorizontal: 20,
    marginTop: 30,
    marginBottom: 20,
    padding: 16,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#fee2e2',
  },
  logoutText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#ef4444',
    marginLeft: 8,
  },
  footer: {
    alignItems: 'center',
    paddingVertical: 30,
  },
  footerText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#64748b',
    marginBottom: 4,
  },
  footerSubtext: {
    fontSize: 12,
    color: '#94a3b8',
  },
});
