import 'package:flutter/foundation.dart';

class ApiConfig {
  static String get baseUrl {
    if (kIsWeb) {
      return 'http://localhost:8080';
    }

    switch (defaultTargetPlatform) {
      case TargetPlatform.android:
        // Android emulator maps host machine localhost to 10.0.2.2
        return 'http://10.0.2.2:8080';
      default:
        return 'http://localhost:8080';
    }
  }

  static String get loginEndpoint => '$baseUrl/api/login';
  static String get mainMenuEndpoint => '$baseUrl/api/main-menu';
  static String get logoutEndpoint => '$baseUrl/api/logout';
  static String get examStartEndpoint => '$baseUrl/api/exam/start';
  static String get examActionEndpoint => '$baseUrl/api/exam/action';
}
