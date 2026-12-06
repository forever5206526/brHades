// Copyright (c) HadePanda - Licensed under GNU GPL
// UTF-8 input conversion for localized text data files.

#ifndef HADEPANDA_ENCODING_HPP
#define HADEPANDA_ENCODING_HPP

#include <climits>
#include <cstdint>
#include <fstream>
#include <iterator>
#include <string>

#if defined(_WIN32) || defined(WIN32)
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
// Match the legacy Windows compatibility header's STRICT definition so the
// Windows SDK does not emit a macro-redefinition warning in this include order.
#ifndef STRICT
#define STRICT
#endif
#include <windows.h>
// The shared Windows compatibility header defines NONLS before including
// windows.h. Pull in the NLS declarations explicitly for code-page conversion.
#ifdef NONLS
#undef NONLS
// windows.h may already have included WinNls.h while NONLS suppressed its
// declarations. Clear only that include guard so the NLS declarations can be
// loaded now; restore NONLS immediately after the include.
#ifdef _WINNLS_
#undef _WINNLS_
#endif
#define HADEPANDA_RESTORE_NONLS
#endif
#include <winnls.h>
#ifdef HADEPANDA_RESTORE_NONLS
#define NONLS
#undef HADEPANDA_RESTORE_NONLS
#endif
#endif

/**
 * Converts UTF-8 text to the Windows system ANSI code page (GetACP()).
 * On non-Windows platforms, UTF-8 remains the internal encoding.
 * Returns false for malformed UTF-8 or characters not representable in the
 * active Windows code page; it never silently replaces characters with '?'.
 */
inline bool hadepanda_utf8_to_system_encoding(const std::string& input, std::string& output) {
#if defined(_WIN32) || defined(WIN32)
    if (input.empty()) {
        output.clear();
        return true;
    }

    if (input.size() > static_cast<size_t>(INT_MAX))
        return false;

    const UINT codePage = GetACP();
    if (codePage == CP_UTF8) {
        output = input;
        return true;
    }

    const int inputLength = static_cast<int>(input.size());
    const int wideLength = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
        input.data(), inputLength, nullptr, 0);
    if (wideLength <= 0)
        return false;

    std::wstring wide(static_cast<size_t>(wideLength), L'\0');
    if (MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
        input.data(), inputLength, &wide[0], wideLength) != wideLength)
        return false;

    BOOL usedDefaultCharacter = FALSE;
    const DWORD flags = WC_NO_BEST_FIT_CHARS;
    const int outputLength = WideCharToMultiByte(codePage, flags,
        wide.data(), wideLength, nullptr, 0, nullptr, &usedDefaultCharacter);
    if (outputLength <= 0 || usedDefaultCharacter)
        return false;

    std::string converted(static_cast<size_t>(outputLength), '\0');
    usedDefaultCharacter = FALSE;
    if (WideCharToMultiByte(codePage, flags, wide.data(), wideLength,
        &converted[0], outputLength, nullptr, &usedDefaultCharacter) != outputLength || usedDefaultCharacter)
        return false;

    output.swap(converted);
    return true;
#else
    output = input;
    return true;
#endif
}



/**
 * Maps the language-specific encoding names used by translated database files
 * to Windows code-page identifiers. This is independent of the machine's ACP.
 */
inline bool hadepanda_codepage_from_name(const std::string& name, unsigned int& codePage) {
    std::string normalized = name;
    for (char& ch : normalized)
        if (ch >= 'A' && ch <= 'Z')
            ch = static_cast<char>(ch - 'A' + 'a');

    if (normalized == "utf-8" || normalized == "utf8") codePage = 65001;
    else if (normalized == "big5" || normalized == "cp950" || normalized == "windows-950") codePage = 950;
    else if (normalized == "gbk" || normalized == "cp936" || normalized == "gb2312" || normalized == "windows-936") codePage = 936;
    else if (normalized == "shift_jis" || normalized == "shift-jis" || normalized == "sjis" || normalized == "cp932" || normalized == "windows-932") codePage = 932;
    else if (normalized == "cp949" || normalized == "uhc" || normalized == "euc-kr" || normalized == "euckr") codePage = 949;
    else if (normalized == "tis-620" || normalized == "tis620" || normalized == "cp874" || normalized == "windows-874") codePage = 874;
    else if (normalized == "cp1250" || normalized == "windows-1250") codePage = 1250;
    else if (normalized == "cp1251" || normalized == "windows-1251") codePage = 1251;
    else if (normalized == "cp1252" || normalized == "windows-1252" || normalized == "latin1") codePage = 1252;
    else if (normalized == "cp1253" || normalized == "windows-1253" || normalized == "greek") codePage = 1253;
    else if (normalized == "cp1254" || normalized == "windows-1254" || normalized == "latin5") codePage = 1254;
    else if (normalized == "cp1255" || normalized == "windows-1255" || normalized == "hebrew") codePage = 1255;
    else if (normalized == "cp1256" || normalized == "windows-1256") codePage = 1256;
    else if (normalized == "cp1257" || normalized == "windows-1257") codePage = 1257;
    else if (normalized == "cp1258" || normalized == "windows-1258") codePage = 1258;
    else if (normalized == "ascii" || normalized == "us-ascii") codePage = 20127;
    else return false;
    return true;
}

/**
 * Converts bytes from an explicitly identified source code page to UTF-8.
 * Legacy code pages are round-trip checked so invalid byte sequences are not
 * silently replaced. The UTF-8 result is suitable for Unicode-native storage.
 */
inline bool hadepanda_codepage_to_utf8(const std::string& input, unsigned int sourceCodePage, std::string& output) {
#if defined(_WIN32) || defined(WIN32)
    if (input.empty()) {
        output.clear();
        return true;
    }
    if (input.size() > static_cast<size_t>(INT_MAX))
        return false;
    if (sourceCodePage == 0)
        sourceCodePage = GetACP();

    const int inputLength = static_cast<int>(input.size());
    if (sourceCodePage == CP_UTF8) {
        const int wideLength = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
            input.data(), inputLength, nullptr, 0);
        if (wideLength <= 0)
            return false;
        output = input;
        return true;
    }

    const int wideLength = MultiByteToWideChar(sourceCodePage, 0,
        input.data(), inputLength, nullptr, 0);
    if (wideLength <= 0)
        return false;
    std::wstring wide(static_cast<size_t>(wideLength), L'\0');
    if (MultiByteToWideChar(sourceCodePage, 0, input.data(), inputLength,
        &wide[0], wideLength) != wideLength)
        return false;

    BOOL usedDefaultCharacter = FALSE;
    const int roundTripLength = WideCharToMultiByte(sourceCodePage, 0,
        wide.data(), wideLength, nullptr, 0, nullptr, &usedDefaultCharacter);
    if (roundTripLength != inputLength || usedDefaultCharacter)
        return false;
    std::string roundTrip(static_cast<size_t>(roundTripLength), '\0');
    usedDefaultCharacter = FALSE;
    if (WideCharToMultiByte(sourceCodePage, 0, wide.data(), wideLength,
        &roundTrip[0], roundTripLength, nullptr, &usedDefaultCharacter) != roundTripLength ||
        usedDefaultCharacter || roundTrip != input)
        return false;

    const int utf8Length = WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS,
        wide.data(), wideLength, nullptr, 0, nullptr, nullptr);
    if (utf8Length <= 0)
        return false;
    std::string utf8(static_cast<size_t>(utf8Length), '\0');
    if (WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS, wide.data(), wideLength,
        &utf8[0], utf8Length, nullptr, nullptr) != utf8Length)
        return false;
    output.swap(utf8);
    return true;
#else
    if (sourceCodePage == 0 || sourceCodePage == 65001) {
        output = input;
        return true;
    }
    return false; // Non-Windows legacy-code-page conversion needs an installed converter.
#endif
}

/** Converts UTF-8 text to a requested Windows code page without best-fit loss. */
inline bool hadepanda_utf8_to_codepage(const std::string& input, unsigned int targetCodePage, std::string& output) {
#if defined(_WIN32) || defined(WIN32)
    if (input.empty()) {
        output.clear();
        return true;
    }
    if (input.size() > static_cast<size_t>(INT_MAX))
        return false;
    if (targetCodePage == 0)
        targetCodePage = GetACP();

    const int inputLength = static_cast<int>(input.size());
    const int wideLength = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
        input.data(), inputLength, nullptr, 0);
    if (wideLength <= 0)
        return false;
    std::wstring wide(static_cast<size_t>(wideLength), L'\0');
    if (MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
        input.data(), inputLength, &wide[0], wideLength) != wideLength)
        return false;

    if (targetCodePage == CP_UTF8) {
        output = input;
        return true;
    }

    BOOL usedDefaultCharacter = FALSE;
    const int outputLength = WideCharToMultiByte(targetCodePage, WC_NO_BEST_FIT_CHARS,
        wide.data(), wideLength, nullptr, 0, nullptr, &usedDefaultCharacter);
    if (outputLength <= 0 || usedDefaultCharacter)
        return false;
    std::string converted(static_cast<size_t>(outputLength), '\0');
    usedDefaultCharacter = FALSE;
    if (WideCharToMultiByte(targetCodePage, WC_NO_BEST_FIT_CHARS,
        wide.data(), wideLength, &converted[0], outputLength, nullptr, &usedDefaultCharacter) != outputLength ||
        usedDefaultCharacter)
        return false;
    output.swap(converted);
    return true;
#else
    if (targetCodePage == 0 || targetCodePage == 65001) {
        output = input;
        return true;
    }
    return false;
#endif
}

/**
 * Converts text between two Windows code pages through Unicode/UTF-8.
 * A code page of 0 means the active Windows ACP; 65001 means UTF-8.
 */
inline bool hadepanda_convert_codepage(const std::string& input, unsigned int sourceCodePage,
    unsigned int targetCodePage, std::string& output) {
#if defined(_WIN32) || defined(WIN32)
    if (sourceCodePage == 0)
        sourceCodePage = GetACP();
    if (targetCodePage == 0)
        targetCodePage = GetACP();
    if (sourceCodePage == targetCodePage) {
        output = input;
        return true;
    }
    std::string utf8;
    if (!hadepanda_codepage_to_utf8(input, sourceCodePage, utf8))
        return false;
    return hadepanda_utf8_to_codepage(utf8, targetCodePage, output);
#else
    if ((sourceCodePage == 0 || sourceCodePage == 65001) &&
        (targetCodePage == 0 || targetCodePage == 65001)) {
        output = input;
        return true;
    }
    return false;
#endif
}


/**
 * Decodes a text buffer into UTF-8. A UTF-8 BOM overrides the supplied legacy
 * code page; otherwise the caller must provide the file's known source code page.
 */
inline bool hadepanda_text_to_utf8(const std::string& input, unsigned int sourceCodePage, std::string& output) {
    const bool hasUtf8Bom = input.size() >= 3 &&
        static_cast<unsigned char>(input[0]) == 0xEF &&
        static_cast<unsigned char>(input[1]) == 0xBB &&
        static_cast<unsigned char>(input[2]) == 0xBF;
    if (hasUtf8Bom) {
        const std::string utf8(input.data() + 3, input.size() - 3);
        return hadepanda_codepage_to_utf8(utf8, 65001, output);
    }
    return hadepanda_codepage_to_utf8(input, sourceCodePage, output);
}

/**
 * Appends a Unicode scalar value as UTF-8.
 * Used for BOM-marked UTF-16/UTF-32 files without relying on locale settings.
 */
inline bool hadepanda_append_utf8_codepoint(std::string& output, uint32_t codepoint) {
    if (codepoint > 0x10FFFF || (codepoint >= 0xD800 && codepoint <= 0xDFFF))
        return false;
    if (codepoint <= 0x7F) {
        output.push_back(static_cast<char>(codepoint));
    } else if (codepoint <= 0x7FF) {
        output.push_back(static_cast<char>(0xC0 | (codepoint >> 6)));
        output.push_back(static_cast<char>(0x80 | (codepoint & 0x3F)));
    } else if (codepoint <= 0xFFFF) {
        output.push_back(static_cast<char>(0xE0 | (codepoint >> 12)));
        output.push_back(static_cast<char>(0x80 | ((codepoint >> 6) & 0x3F)));
        output.push_back(static_cast<char>(0x80 | (codepoint & 0x3F)));
    } else {
        output.push_back(static_cast<char>(0xF0 | (codepoint >> 18)));
        output.push_back(static_cast<char>(0x80 | ((codepoint >> 12) & 0x3F)));
        output.push_back(static_cast<char>(0x80 | ((codepoint >> 6) & 0x3F)));
        output.push_back(static_cast<char>(0x80 | (codepoint & 0x3F)));
    }
    return true;
}

/**
 * Decodes BOM-marked UTF-16 LE/BE and UTF-32 LE/BE data into UTF-8.
 * A BOM is mandatory so that binary or legacy files are never guessed as Unicode.
 */
inline bool hadepanda_decode_unicode_bom(const std::string& input, std::string& output) {
    if (input.size() >= 4) {
        const unsigned char b0 = static_cast<unsigned char>(input[0]);
        const unsigned char b1 = static_cast<unsigned char>(input[1]);
        const unsigned char b2 = static_cast<unsigned char>(input[2]);
        const unsigned char b3 = static_cast<unsigned char>(input[3]);
        const bool utf32le = b0 == 0xFF && b1 == 0xFE && b2 == 0x00 && b3 == 0x00;
        const bool utf32be = b0 == 0x00 && b1 == 0x00 && b2 == 0xFE && b3 == 0xFF;
        if (utf32le || utf32be) {
            if ((input.size() - 4) % 4 != 0)
                return false;
            std::string decoded;
            decoded.reserve(input.size());
            for (size_t i = 4; i < input.size(); i += 4) {
                const unsigned char a = static_cast<unsigned char>(input[i]);
                const unsigned char b = static_cast<unsigned char>(input[i + 1]);
                const unsigned char c = static_cast<unsigned char>(input[i + 2]);
                const unsigned char d = static_cast<unsigned char>(input[i + 3]);
                const uint32_t cp = utf32le
                    ? (static_cast<uint32_t>(a) | (static_cast<uint32_t>(b) << 8) |
                       (static_cast<uint32_t>(c) << 16) | (static_cast<uint32_t>(d) << 24))
                    : ((static_cast<uint32_t>(a) << 24) | (static_cast<uint32_t>(b) << 16) |
                       (static_cast<uint32_t>(c) << 8) | static_cast<uint32_t>(d));
                if (!hadepanda_append_utf8_codepoint(decoded, cp))
                    return false;
            }
            output.swap(decoded);
            return true;
        }
    }

    if (input.size() >= 2) {
        const unsigned char b0 = static_cast<unsigned char>(input[0]);
        const unsigned char b1 = static_cast<unsigned char>(input[1]);
        const bool utf16le = b0 == 0xFF && b1 == 0xFE;
        const bool utf16be = b0 == 0xFE && b1 == 0xFF;
        if (utf16le || utf16be) {
            if ((input.size() - 2) % 2 != 0)
                return false;
            std::string decoded;
            decoded.reserve(input.size() * 2);
            for (size_t i = 2; i < input.size(); i += 2) {
                const unsigned char a = static_cast<unsigned char>(input[i]);
                const unsigned char b = static_cast<unsigned char>(input[i + 1]);
                uint32_t cp = utf16le
                    ? (static_cast<uint32_t>(a) | (static_cast<uint32_t>(b) << 8))
                    : ((static_cast<uint32_t>(a) << 8) | static_cast<uint32_t>(b));
                if (cp >= 0xD800 && cp <= 0xDBFF) {
                    if (i + 3 >= input.size())
                        return false;
                    const unsigned char c = static_cast<unsigned char>(input[i + 2]);
                    const unsigned char d = static_cast<unsigned char>(input[i + 3]);
                    const uint32_t low = utf16le
                        ? (static_cast<uint32_t>(c) | (static_cast<uint32_t>(d) << 8))
                        : ((static_cast<uint32_t>(c) << 8) | static_cast<uint32_t>(d));
                    if (low < 0xDC00 || low > 0xDFFF)
                        return false;
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (low - 0xDC00);
                    i += 2;
                } else if (cp >= 0xDC00 && cp <= 0xDFFF) {
                    return false;
                }
                if (!hadepanda_append_utf8_codepoint(decoded, cp))
                    return false;
            }
            output.swap(decoded);
            return true;
        }
    }
    return false;
}

/**
 * Detects UTF-8 (with/without BOM), BOM-marked UTF-16/UTF-32, or decodes a
 * legacy file using its declared source code page (default: Windows ACP).
 * Output is always UTF-8 for Unicode-native parsers.
 */
inline bool hadepanda_utf8_data_to_utf8(const std::string& input, std::string& output, unsigned int sourceCodePage = 0) {
    std::string unicodeText;
    if (hadepanda_decode_unicode_bom(input, unicodeText)) {
        output.swap(unicodeText);
        return true;
    }

    const bool hasUtf16Bom = input.size() >= 2 &&
        ((static_cast<unsigned char>(input[0]) == 0xFF && static_cast<unsigned char>(input[1]) == 0xFE) ||
         (static_cast<unsigned char>(input[0]) == 0xFE && static_cast<unsigned char>(input[1]) == 0xFF));
    const bool hasUtf32Bom = input.size() >= 4 &&
        ((static_cast<unsigned char>(input[0]) == 0xFF && static_cast<unsigned char>(input[1]) == 0xFE &&
          static_cast<unsigned char>(input[2]) == 0x00 && static_cast<unsigned char>(input[3]) == 0x00) ||
         (static_cast<unsigned char>(input[0]) == 0x00 && static_cast<unsigned char>(input[1]) == 0x00 &&
          static_cast<unsigned char>(input[2]) == 0xFE && static_cast<unsigned char>(input[3]) == 0xFF));
    if (hasUtf16Bom || hasUtf32Bom)
        return false;

    const bool hasUtf8Bom = input.size() >= 3 &&
        static_cast<unsigned char>(input[0]) == 0xEF &&
        static_cast<unsigned char>(input[1]) == 0xBB &&
        static_cast<unsigned char>(input[2]) == 0xBF;
    const std::string text = hasUtf8Bom
        ? std::string(input.data() + 3, input.size() - 3)
        : input;

#if defined(_WIN32) || defined(WIN32)
    if (text.size() > static_cast<size_t>(INT_MAX))
        return false;
    if (text.empty()) {
        output.clear();
        return true;
    }
    const int validLength = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
        text.data(), static_cast<int>(text.size()), nullptr, 0);
    if (validLength > 0) {
        output = text;
        return true;
    }
    if (hasUtf8Bom)
        return false;
#else
    if (hasUtf8Bom || sourceCodePage == 0 || sourceCodePage == 65001) {
        output = text;
        return true;
    }
#endif

    if (sourceCodePage != 0)
        return hadepanda_codepage_to_utf8(text, sourceCodePage, output);

#if defined(_WIN32) || defined(WIN32)
    // The active Windows ACP is the default legacy source encoding.
    // Other legacy encodings must be identified explicitly; byte sequences can
    // be valid in multiple code pages, so guessing could silently corrupt text.
    return hadepanda_codepage_to_utf8(text, GetACP(), output);
#else
    return hadepanda_codepage_to_utf8(text, sourceCodePage, output);
#endif
}

/** Reads a file as UTF-8 for Unicode-native processing, auto-detecting UTF-8/BOM or legacy ACP. */
inline bool hadepanda_read_text_file_utf8(const std::string& path, std::string& output, unsigned int sourceCodePage = 0) {
    std::ifstream file(path.c_str(), std::ios::in | std::ios::binary);
    if (!file.is_open())
        return false;
    const std::string raw((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    if (file.bad())
        return false;
    std::string decoded;
    if (!hadepanda_utf8_data_to_utf8(raw, decoded, sourceCodePage))
        return false;
    output.swap(decoded);
    return true;
}


/**
 * Converts UTF-8 comment text to ACP with replacement for characters unavailable
 * in the legacy code page. This lossy path is only used for comment-only lines;
 * executable/configuration values remain strict and are never silently changed.
 */
inline bool hadepanda_utf8_comment_to_system_encoding(const std::string& input, std::string& output) {
#if defined(_WIN32) || defined(WIN32)
    if (input.empty()) {
        output.clear();
        return true;
    }
    if (input.size() > static_cast<size_t>(INT_MAX))
        return false;
    const UINT codePage = GetACP();
    if (codePage == CP_UTF8) {
        output = input;
        return true;
    }
    const int wideLength = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
        input.data(), static_cast<int>(input.size()), nullptr, 0);
    if (wideLength <= 0)
        return false;
    std::wstring wide(static_cast<size_t>(wideLength), L'\0');
    if (MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
        input.data(), static_cast<int>(input.size()), &wide[0], wideLength) != wideLength)
        return false;
    BOOL usedDefaultCharacter = FALSE;
    const char replacement = '?';
    const int outputLength = WideCharToMultiByte(codePage, 0, wide.data(), wideLength,
        nullptr, 0, &replacement, &usedDefaultCharacter);
    if (outputLength <= 0)
        return false;
    std::string converted(static_cast<size_t>(outputLength), '\0');
    usedDefaultCharacter = FALSE;
    if (WideCharToMultiByte(codePage, 0, wide.data(), wideLength, &converted[0],
        outputLength, &replacement, &usedDefaultCharacter) != outputLength)
        return false;
    output.swap(converted);
    return true;
#else
    output = input;
    return true;
#endif
}

/** Convert UTF-8 lines to ACP, replacing unrepresentable characters only in standalone comments. */
inline bool hadepanda_utf8_text_to_system_encoding(const std::string& input, std::string& output) {
    std::string converted;
    converted.reserve(input.size());
    size_t lineStart = 0;
    while (lineStart < input.size()) {
        const size_t lineEnd = input.find('\n', lineStart);
        const size_t lineLength = lineEnd == std::string::npos ? input.size() - lineStart : lineEnd - lineStart;
        const std::string line = input.substr(lineStart, lineLength);
        std::string convertedLine;
        if (!hadepanda_utf8_to_system_encoding(line, convertedLine)) {
            const size_t first = line.find_first_not_of(" \t\r");
            const bool commentOnly = first != std::string::npos &&
                (line.compare(first, 2, "//") == 0 || line.compare(first, 2, "/*") == 0 ||
                 line[first] == '#' || line[first] == ';' || line[first] == '*');
            if (!commentOnly || !hadepanda_utf8_comment_to_system_encoding(line, convertedLine))
                return false;
        }
        converted.append(convertedLine);
        if (lineEnd != std::string::npos)
            converted.push_back('\n');
        lineStart = lineEnd == std::string::npos ? input.size() : lineEnd + 1;
    }
    output.swap(converted);
    return true;
}

/**
 * Converts a BOM-marked NPC script from UTF-8 to the active Windows code page.
 * A legacy cutin resource name that is not valid UTF-8 is preserved byte-for-byte
 * inside its quoted argument; all text outside that resource name is converted.
 */
inline bool hadepanda_utf8_script_to_system_encoding(const std::string& input, std::string& output) {
#if defined(_WIN32) || defined(WIN32)
    std::string converted;
    converted.reserve(input.size());
    size_t lineStart = 0;

    while (lineStart < input.size()) {
        const size_t lineEnd = input.find('\n', lineStart);
        const size_t lineLength = (lineEnd == std::string::npos) ? input.size() - lineStart : lineEnd - lineStart;
        const std::string line = input.substr(lineStart, lineLength);
        const size_t first = line.find_first_not_of(" \t\r");
        bool handledCutin = false;

        if (first != std::string::npos && line.compare(first, 5, "cutin") == 0 &&
            first + 5 < line.size() && (line[first + 5] == ' ' || line[first + 5] == '\t')) {
            const size_t quoteStart = line.find('"', first + 5);
            if (quoteStart != std::string::npos) {
                size_t quoteEnd = std::string::npos;
                bool escaped = false;
                for (size_t i = quoteStart + 1; i < line.size(); ++i) {
                    if (line[i] == '"' && !escaped) {
                        quoteEnd = i;
                        break;
                    }
                    if (line[i] == '\\' && !escaped)
                        escaped = true;
                    else
                        escaped = false;
                }

                if (quoteEnd != std::string::npos) {
                    const std::string prefix = line.substr(0, quoteStart);
                    const std::string resource = line.substr(quoteStart, quoteEnd - quoteStart + 1);
                    const std::string suffix = line.substr(quoteEnd + 1);
                    std::string convertedPrefix, convertedResource, convertedSuffix;

                    if (!hadepanda_utf8_to_system_encoding(prefix, convertedPrefix) ||
                        !hadepanda_utf8_to_system_encoding(suffix, convertedSuffix))
                        return false;

                    const int resourceWideLength = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
                        resource.data(), static_cast<int>(resource.size()), nullptr, 0);
                    if (resourceWideLength > 0) {
                        if (!hadepanda_utf8_to_system_encoding(resource, convertedResource)) {
                            // Some UTF-8 NPC files contain a CP949 cutin filename
                            // that was previously decoded as Latin-1 characters.
                            // Rebuild the original bytes only when every code point
                            // is byte-sized and the result round-trips through CP949.
                            std::wstring resourceWide(static_cast<size_t>(resourceWideLength), L'\0');
                            if (MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS,
                                resource.data(), static_cast<int>(resource.size()),
                                &resourceWide[0], resourceWideLength) != resourceWideLength)
                                return false;

                            std::string legacyResource;
                            legacyResource.reserve(resourceWide.size());
                            for (wchar_t ch : resourceWide) {
                                if (static_cast<unsigned int>(ch) > 0xFF)
                                    return false;
                                legacyResource.push_back(static_cast<char>(ch));
                            }

                            const int legacyWideLength = MultiByteToWideChar(949, 0,
                                legacyResource.data(), static_cast<int>(legacyResource.size()), nullptr, 0);
                            if (legacyWideLength <= 0)
                                return false;
                            std::wstring legacyWide(static_cast<size_t>(legacyWideLength), L'\0');
                            if (MultiByteToWideChar(949, 0, legacyResource.data(),
                                static_cast<int>(legacyResource.size()), &legacyWide[0],
                                legacyWideLength) != legacyWideLength)
                                return false;
                            const int roundTripLength = WideCharToMultiByte(949, 0,
                                legacyWide.data(), legacyWideLength, nullptr, 0, nullptr, nullptr);
                            if (roundTripLength != static_cast<int>(legacyResource.size()))
                                return false;
                            std::string roundTrip(static_cast<size_t>(roundTripLength), '\0');
                            if (WideCharToMultiByte(949, 0, legacyWide.data(), legacyWideLength,
                                &roundTrip[0], roundTripLength, nullptr, nullptr) != roundTripLength ||
                                roundTrip != legacyResource)
                                return false;
                            convertedResource.swap(legacyResource);
                        }
                    } else {
                        const int legacyWideLength = MultiByteToWideChar(949, 0,
                            resource.data(), static_cast<int>(resource.size()), nullptr, 0);
                        if (legacyWideLength <= 0)
                            return false;
                        std::wstring legacyWide(static_cast<size_t>(legacyWideLength), L'\0');
                        if (MultiByteToWideChar(949, 0, resource.data(), static_cast<int>(resource.size()),
                            &legacyWide[0], legacyWideLength) != legacyWideLength)
                            return false;
                        const int roundTripLength = WideCharToMultiByte(949, 0, legacyWide.data(),
                            legacyWideLength, nullptr, 0, nullptr, nullptr);
                        if (roundTripLength != static_cast<int>(resource.size()))
                            return false;
                        std::string roundTrip(static_cast<size_t>(roundTripLength), '\0');
                        if (WideCharToMultiByte(949, 0, legacyWide.data(), legacyWideLength,
                            &roundTrip[0], roundTripLength, nullptr, nullptr) != roundTripLength ||
                            roundTrip != resource)
                            return false;
                        // Preserve only byte-valid, round-trippable legacy CP949 resource names.
                        convertedResource = resource;
                    }

                    converted.append(convertedPrefix);
                    converted.append(convertedResource);
                    converted.append(convertedSuffix);
                    handledCutin = true;
                }
            }
        }

        if (!handledCutin) {
            std::string convertedLine;
            if (!hadepanda_utf8_to_system_encoding(line, convertedLine))
                return false;
            converted.append(convertedLine);
        }

        if (lineEnd != std::string::npos)
            converted.push_back('\n');
        lineStart = (lineEnd == std::string::npos) ? input.size() : lineEnd + 1;
    }

    output.swap(converted);
    return true;
#else
    output = input;
    return true;
#endif
}

/**
 * Detects UTF-8, BOM-marked UTF-16/UTF-32, or legacy system-code-page text,
 * then converts it to the active Windows system code page (GetACP()).
 * For NPC scripts, valid UTF-8 retains the legacy CP949 cutin-resource exception.
 */
inline bool hadepanda_utf8_data_to_system_encoding(const std::string& input, std::string& output,
    bool npcScript = false, unsigned int sourceCodePage = 0) {
    std::string utf8Text;
    if (!hadepanda_utf8_data_to_utf8(input, utf8Text, sourceCodePage)) {
        const bool hasUtf8Bom = input.size() >= 3 &&
            static_cast<unsigned char>(input[0]) == 0xEF &&
            static_cast<unsigned char>(input[1]) == 0xBB &&
            static_cast<unsigned char>(input[2]) == 0xBF;
        const bool hasUtf16Bom = input.size() >= 2 &&
            ((static_cast<unsigned char>(input[0]) == 0xFF && static_cast<unsigned char>(input[1]) == 0xFE) ||
             (static_cast<unsigned char>(input[0]) == 0xFE && static_cast<unsigned char>(input[1]) == 0xFF));
        const bool hasUtf32Bom = input.size() >= 4 &&
            ((static_cast<unsigned char>(input[0]) == 0xFF && static_cast<unsigned char>(input[1]) == 0xFE &&
              static_cast<unsigned char>(input[2]) == 0x00 && static_cast<unsigned char>(input[3]) == 0x00) ||
             (static_cast<unsigned char>(input[0]) == 0x00 && static_cast<unsigned char>(input[1]) == 0x00 &&
              static_cast<unsigned char>(input[2]) == 0xFE && static_cast<unsigned char>(input[3]) == 0xFF));
        if (hasUtf8Bom || hasUtf16Bom || hasUtf32Bom || sourceCodePage != 0)
            return false;
        // Preserve unknown BOM-less legacy data byte-for-byte; never corrupt it by guessing.
        output = input;
        return true;
    }

    if (npcScript) {
        const bool hasUtf8Bom = input.size() >= 3 &&
            static_cast<unsigned char>(input[0]) == 0xEF &&
            static_cast<unsigned char>(input[1]) == 0xBB &&
            static_cast<unsigned char>(input[2]) == 0xBF;
        const bool hasUnicodeBom = input.size() >= 2 &&
            ((static_cast<unsigned char>(input[0]) == 0xFF && static_cast<unsigned char>(input[1]) == 0xFE) ||
             (static_cast<unsigned char>(input[0]) == 0xFE && static_cast<unsigned char>(input[1]) == 0xFF));
        const bool hasUtf32Bom = input.size() >= 4 &&
            ((static_cast<unsigned char>(input[0]) == 0xFF && static_cast<unsigned char>(input[1]) == 0xFE &&
              static_cast<unsigned char>(input[2]) == 0x00 && static_cast<unsigned char>(input[3]) == 0x00) ||
             (static_cast<unsigned char>(input[0]) == 0x00 && static_cast<unsigned char>(input[1]) == 0x00 &&
              static_cast<unsigned char>(input[2]) == 0xFE && static_cast<unsigned char>(input[3]) == 0xFF));
        if (hasUtf8Bom || hasUnicodeBom || hasUtf32Bom || sourceCodePage == 65001 || sourceCodePage == 0) {
            std::string converted;
            if (hadepanda_utf8_script_to_system_encoding(utf8Text, converted)) {
                output.swap(converted);
                return true;
            }
            if (hasUtf8Bom || hasUnicodeBom || hasUtf32Bom)
                return false;
        }
    }

    // Never pass valid UTF-8 bytes through to legacy parsers when the active
    // system code page cannot represent them. That would create mixed-encoding
    // script/config data. Fail explicitly instead of silently mis-decoding it.
    if (!hadepanda_utf8_text_to_system_encoding(utf8Text, output))
        return false;
    return true;
}

/**
 * Reads a text data file in binary mode and converts it to the system
 * initialization encoding. UTF BOMs are authoritative; BOM-less UTF-8 is
 * validated strictly; legacy files use the system ANSI code page by default.
 */
inline bool hadepanda_read_text_file(const std::string& path, std::string& output,
    bool npcScript = false, unsigned int sourceCodePage = 0) {
    std::ifstream file(path.c_str(), std::ios::in | std::ios::binary);
    if (!file.is_open())
        return false;
    const std::string raw((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    if (file.bad())
        return false;
    std::string converted;
    if (!hadepanda_utf8_data_to_system_encoding(raw, converted, npcScript, sourceCodePage))
        return false;
    output.swap(converted);
    return true;
}

#endif // HADEPANDA_ENCODING_HPP
