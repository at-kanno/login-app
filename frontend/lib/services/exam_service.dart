import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config/api_config.dart';
import '../models/exercise_session.dart';

class ExamService {
  Future<ExerciseSession> startExam({
    required int userId,
    required int category,
  }) async {
    final response = await http
        .post(
          Uri.parse(ApiConfig.examStartEndpoint),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'user_id': userId,
            'category': category,
          }),
        )
        .timeout(const Duration(seconds: 15));

    final body = jsonDecode(response.body) as Map<String, dynamic>;
    if (response.statusCode != 200) {
      throw Exception(body['message'] as String? ?? 'Failed to start exam.');
    }

    return ExerciseSession.fromJson(body);
  }

  Future<ExerciseSession> sendAction(Map<String, dynamic> payload) async {
    final response = await http
        .post(
          Uri.parse(ApiConfig.examActionEndpoint),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode(payload),
        )
        .timeout(const Duration(seconds: 15));

    final body = jsonDecode(response.body) as Map<String, dynamic>;
    if (response.statusCode != 200) {
      throw Exception(body['message'] as String? ?? 'Failed to update exam.');
    }

    return ExerciseSession.fromJson(body);
  }
}
