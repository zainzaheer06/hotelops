import React from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  SafeAreaView,
  I18nManager,
} from 'react-native';
import { useSelector } from 'react-redux';
import { useTranslation } from 'react-i18next';
import { Ionicons } from '@expo/vector-icons';

export default function HomeScreen({ navigation }) {
  const { user } = useSelector((state) => state.auth);
  const { t } = useTranslation();

 const menuItems = [
  {
    title: t('home.requestService'),
    subtitle: t('services.categories.roomService.description'),
    icon: 'add-circle',
    color: '#2563eb',
    onPress: () => navigation.navigate('Services'),
  },
  {
    title: t('home.myRequests'),
    subtitle: t('requests.noRequestsDesc'),
    icon: 'list-outline',
    color: '#10b981',
    onPress: () => navigation.navigate('Requests'),
  },
  {
    title: t('settings.language'),
    subtitle: t('settings.changeLanguage'),
    icon: 'language-outline',
    color: '#f59e0b',
    onPress: () => navigation.navigate('LanguageSelection', { fromSettings: true }),
  },
  {
    title: t('settings.title'),
    subtitle: t('settings.profile'),
    icon: 'person-outline',
    color: '#8b5cf6',
    onPress: () => navigation.navigate('Profile'),
  },
];

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return t('home.goodMorning', 'Good Morning');
    if (hour < 18) return t('home.goodAfternoon', 'Good Afternoon');
    return t('home.goodEvening', 'Good Evening');
  };

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Modern Header with Gradient */}
        <View style={styles.headerContainer}>
          <View style={[styles.header, I18nManager.isRTL && styles.headerRTL]}>
            {/* Avatar with Status */}
            <View style={styles.avatarWrapper}>
              <View style={styles.avatarCircle}>
                <Ionicons name="person" size={36} color="#fff" />
              </View>
              <View style={styles.statusDot} />
            </View>
            
            {/* User Info */}
            <View style={[styles.headerText, I18nManager.isRTL && styles.headerTextRTL]}>
              <Text style={[styles.greeting, I18nManager.isRTL && styles.textRTL]}>
                {getGreeting()}
              </Text>
              <Text style={[styles.userName, I18nManager.isRTL && styles.textRTL]}>
                {user?.first_name ? `${user.first_name} ${user.last_name || ''}`.trim() : 'Guest User'}
              </Text>
            </View>
          </View>

          {/* Room Info Card */}
          {user?.guest_profile?.room_id && (
            <View style={[styles.roomCard, I18nManager.isRTL && styles.roomCardRTL]}>
              <View style={styles.roomIconContainer}>
                <Ionicons name="bed-outline" size={20} color="#2563eb" />
              </View>
              <View style={styles.roomInfo}>
                <Text style={[styles.roomLabel, I18nManager.isRTL && styles.textRTL]}>
                  {t('home.yourRoom', 'Your Room')}
                </Text>
                <Text style={[styles.roomNumber, I18nManager.isRTL && styles.textRTL]}>
                  {t('home.roomNumber', { number: user.guest_profile.room?.number || user.guest_profile.room_id })}
                </Text>
              </View>
            </View>
          )}
        </View>

        {/* Quick Actions Section */}
        <View style={styles.sectionHeader}>
          <Text style={[styles.sectionTitle, I18nManager.isRTL && styles.textRTL]}>
            {t('home.quickActions')}
          </Text>
        </View>

        <View style={styles.menu}>
          {menuItems.map((item, index) => (
            <TouchableOpacity
              key={index}
              style={[styles.menuItem, I18nManager.isRTL && styles.menuItemRTL]}
              onPress={item.onPress}
              activeOpacity={0.7}
            >
              <View style={[styles.menuContent, I18nManager.isRTL && styles.menuContentRTL]}>
                <View style={[styles.iconContainer, { backgroundColor: item.color + '15' }]}>
                  <Ionicons name={item.icon} size={26} color={item.color} />
                </View>
                <View style={styles.menuText}>
                  <Text style={[styles.menuTitle, I18nManager.isRTL && styles.textRTL]}>
                    {item.title}
                  </Text>
                  <Text style={[styles.menuSubtitle, I18nManager.isRTL && styles.textRTL]} numberOfLines={1}>
                    {item.subtitle}
                  </Text>
                </View>
              </View>
              <View style={[styles.arrowCircle, { backgroundColor: item.color + '10' }]}>
                <Ionicons 
                  name={I18nManager.isRTL ? "chevron-back" : "chevron-forward"} 
                  size={18} 
                  color={item.color} 
                />
              </View>
            </TouchableOpacity>
          ))}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f1f5f9',
  },
  headerContainer: {
    backgroundColor: '#2563eb',
    paddingTop: 20,
    paddingBottom: 30,
    borderBottomLeftRadius: 30,
    borderBottomRightRadius: 30,
    shadowColor: '#2563eb',
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.3,
    shadowRadius: 12,
    elevation: 8,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 24,
    paddingTop: 8,
  },
  headerRTL: {
    flexDirection: 'row-reverse',
  },
  avatarWrapper: {
    position: 'relative',
    marginRight: I18nManager.isRTL ? 0 : 16,
    marginLeft: I18nManager.isRTL ? 16 : 0,
  },
  avatarCircle: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: 'rgba(255, 255, 255, 0.2)',
    justifyContent: 'center',
    alignItems: 'center',
    borderWidth: 3,
    borderColor: 'rgba(255, 255, 255, 0.3)',
  },
  statusDot: {
    position: 'absolute',
    bottom: 2,
    right: I18nManager.isRTL ? undefined : 2,
    left: I18nManager.isRTL ? 2 : undefined,
    width: 14,
    height: 14,
    borderRadius: 7,
    backgroundColor: '#10b981',
    borderWidth: 2,
    borderColor: '#2563eb',
  },
  headerText: {
    flex: 1,
  },
  headerTextRTL: {
    alignItems: 'flex-end',
  },
  greeting: {
    fontSize: 15,
    color: 'rgba(255, 255, 255, 0.9)',
    fontWeight: '500',
    marginBottom: 4,
  },
  userName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#ffffff',
    letterSpacing: 0.3,
  },
  roomCard: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(255, 255, 255, 0.15)',
    marginHorizontal: 24,
    marginTop: 20,
    padding: 16,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: 'rgba(255, 255, 255, 0.2)',
  },
  roomCardRTL: {
    flexDirection: 'row-reverse',
  },
  roomIconContainer: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: 'rgba(255, 255, 255, 0.9)',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: I18nManager.isRTL ? 0 : 12,
    marginLeft: I18nManager.isRTL ? 12 : 0,
  },
  roomInfo: {
    flex: 1,
  },
  roomLabel: {
    fontSize: 12,
    color: 'rgba(255, 255, 255, 0.8)',
    fontWeight: '500',
    marginBottom: 2,
  },
  roomNumber: {
    fontSize: 16,
    color: '#ffffff',
    fontWeight: 'bold',
  },
  textRTL: {
    textAlign: 'right',
    writingDirection: 'rtl',
  },
  sectionHeader: {
    paddingHorizontal: 24,
    paddingTop: 24,
    paddingBottom: 12,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1e293b',
    letterSpacing: 0.3,
  },
  menu: {
    paddingHorizontal: 20,
    paddingBottom: 20,
  },
  menuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: 'white',
    padding: 18,
    borderRadius: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.08,
    shadowRadius: 8,
    elevation: 3,
  },
  menuItemRTL: {
    flexDirection: 'row-reverse',
  },
  menuContent: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  menuContentRTL: {
    flexDirection: 'row-reverse',
  },
  iconContainer: {
    width: 52,
    height: 52,
    borderRadius: 26,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: I18nManager.isRTL ? 0 : 14,
    marginLeft: I18nManager.isRTL ? 14 : 0,
  },
  menuText: {
    flex: 1,
  },
  menuTitle: {
    fontSize: 17,
    fontWeight: '700',
    color: '#1e293b',
    marginBottom: 4,
    letterSpacing: 0.2,
  },
  menuSubtitle: {
    fontSize: 13,
    color: '#64748b',
    lineHeight: 18,
  },
  arrowCircle: {
    width: 32,
    height: 32,
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
    marginLeft: I18nManager.isRTL ? 0 : 8,
    marginRight: I18nManager.isRTL ? 8 : 0,
  },
});